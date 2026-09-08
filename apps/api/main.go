// Atlas control-plane gateway: REST (public), RBAC, idempotency, tracing.
// Live wiring: PostgreSQL (metadata), Kafka/Redpanda (events), Dex OIDC (JWT),
// Temporal (TCP health + workflow start via worker queue event), Prometheus metrics.
package main

import (
	"context"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func env(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

func main() {
	cfg := Config{
		Addr:          ":" + env("PORT", "8080"),
		DatabaseURL:   env("DATABASE_URL", "postgres://atlas:atlas@localhost:55432/atlas?sslmode=disable"),
		KafkaBrokers:  env("KAFKA_BROKERS", "localhost:19092"),
		TemporalAddr:  env("TEMPORAL_ADDRESS", "localhost:7233"),
		OIDCIssuer:    env("OIDC_ISSUER", "http://localhost:5556/dex"),
		Mode:          env("ATLAS_MODE", "local"),
	}
	if err := openDB(cfg.DatabaseURL); err != nil {
		if cfg.Mode == "prod" || cfg.Mode == "live" {
			log.Fatalf("database required in mode=%s: %v", cfg.Mode, err)
		}
		log.Printf("WARN: running without database: %v", err)
	}
	if err := checkSchema(); err != nil {
		log.Printf("WARN: schema check: %v", err)
	}
	initKafka(cfg.KafkaBrokers)
	initAuth(cfg.OIDCIssuer)

	mux := http.NewServeMux()
	registerRoutes(mux)
	srv := &http.Server{Addr: cfg.Addr, Handler: mux, ReadHeaderTimeout: 10 * time.Second}
	go func() {
		log.Printf("atlas-api listening on %s mode=%s", cfg.Addr, cfg.Mode)
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			log.Fatalf("listen: %v", err)
		}
	}()
	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGTERM, syscall.SIGINT)
	<-stop
	log.Print("draining...")
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	_ = srv.Shutdown(ctx)
	closeKafka()
	log.Print("stopped")
}
