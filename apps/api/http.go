package main

import (
	"database/sql"
	"encoding/json"
	"net"
	"net/http"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promhttp"
)

var (
	httpDur = prometheus.NewHistogramVec(prometheus.HistogramOpts{
		Name: "atlas_api_request_duration_seconds", Help: "API latency.",
	}, []string{"route", "code"})
	runsTotal = prometheus.NewCounterVec(prometheus.CounterOpts{
		Name: "atlas_pipeline_runs_total", Help: "Pipeline runs started.",
	}, []string{"pipeline"})
	runsFailed = prometheus.NewCounterVec(prometheus.CounterOpts{
		Name: "atlas_pipeline_failures_total", Help: "Pipeline runs failed.",
	}, []string{"pipeline"})
)

func init() {
	prometheus.MustRegister(httpDur, runsTotal, runsFailed)
}

func write(w http.ResponseWriter, v any, code int) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(v)
}

func readJSON(r *http.Request, v any) error {
	defer r.Body.Close()
	return json.NewDecoder(http.MaxBytesReader(nil, r.Body, 1<<20)).Decode(v)
}

func health(w http.ResponseWriter, r *http.Request) {
	write(w, map[string]string{"status": "ok", "service": "atlas-api"}, 200)
}

// ready verifies actual dependencies (§44): postgres, kafka, temporal.
func ready(w http.ResponseWriter, r *http.Request) {
	deps := map[string]bool{}
	if db != nil {
		deps["postgres"] = db.Ping() == nil
	} else {
		deps["postgres"] = false
	}
	deps["kafka"] = kafkaReachable()
	deps["temporal"] = tcpOK(temporalAddr(), 5*time.Second)
	ok := deps["postgres"] && deps["kafka"] && deps["temporal"]
	code := 200
	if !ok {
		code = 503
	}
	write(w, map[string]any{"ready": ok, "dependencies": deps}, code)
}

func kafkaReachable() bool {
	if len(kafkaBrokers) == 0 {
		return false
	}
	return tcpOK(kafkaBrokers[0], 5*time.Second)
}

func tcpOK(addr string, to time.Duration) bool {
	if _, _, err := net.SplitHostPort(addr); err != nil {
		addr += ":7233"
	}
	c, err := net.DialTimeout("tcp", addr, to)
	if err != nil {
		return false
	}
	_ = c.Close()
	return true
}

func temporalAddr() string { return env("TEMPORAL_ADDRESS", "localhost:7233") }

func metricsHandler() http.Handler { return promhttp.Handler() }

var _ = sql.ErrNoRows
