package main

import (
	"context"
	"crypto/rand"
	"encoding/json"
	"errors"
	"log"
	"strings"
	"time"

	"github.com/segmentio/kafka-go"
)

var errNoWriter = errors.New("no kafka writer")

func randRead(b []byte) (int, error) { return rand.Read(b) }

// Topics mirrors packages/common/events.py TOPICS.
var Topics = []string{
	"atlas.source.events", "atlas.ingestion.events", "atlas.schema.events",
	"atlas.quality.events", "atlas.pipeline.events", "atlas.execution.events",
	"atlas.alert.events", "atlas.audit.events",
}

var writers = map[string]*kafka.Writer{}
var kafkaBrokers []string

func initKafka(brokers string) {
	kafkaBrokers = strings.Split(brokers, ",")
	for _, t := range Topics {
		writers[t] = &kafka.Writer{
			Addr:         kafka.TCP(kafkaBrokers...),
			Topic:        t,
			Balancer:     &kafka.Hash{},
			RequiredAcks: kafka.RequireAll,
			Async:        false,
		}
	}
}

func closeKafka() {
	for _, w := range writers {
		_ = w.Close()
	}
}

func newID() string { return uuidNew() }

func uuidNew() string {
	// stdlib-only UUID4 hex (no extra deps beyond kafka/jwt/pq/prom).
	var b [16]byte
	_, _ = randRead(b[:])
	b[6] = (b[6] & 0x0f) | 0x40
	b[8] = (b[8] & 0x3f) | 0x80
	const hexd = "0123456789abcdef"
	out := make([]byte, 32)
	for i, v := range b {
		out[i*2] = hexd[v>>4]
		out[i*2+1] = hexd[v&0x0f]
	}
	return string(out)
}

// produceEvent publishes a versioned envelope; returns event_id.
// In local mode without a broker it logs and returns a locally generated id
// (caller records degraded=true); live/prod returns broker errors.
func produceEvent(topic string, eventType string, payload map[string]any, traceID string) (string, error) {
	id := uuidNew()
	if traceID == "" {
		traceID = uuidNew()[:16]
	}
	env := map[string]any{
		"event_id": id, "event_type": eventType, "version": 1,
		"source_id": payload["source_id"], "dataset_id": payload["dataset_id"],
		"timestamp": time.Now().UTC().Format(time.RFC3339), "payload": payload, "trace_id": traceID,
	}
	body, _ := json.Marshal(env)
	w, ok := writers[topic]
	if !ok || w == nil {
		return id, errNoWriter
	}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := w.WriteMessages(ctx, kafka.Message{Key: []byte(id), Value: body}); err != nil {
		log.Printf("kafka produce %s failed: %v", topic, err)
		return id, err
	}
	return id, nil
}
