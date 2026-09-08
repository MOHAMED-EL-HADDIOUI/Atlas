package main

// Config for the gateway; validated at startup (fail fast in live/prod).
type Config struct {
	Addr         string
	DatabaseURL  string
	KafkaBrokers string
	TemporalAddr string
	OIDCIssuer   string
	Mode         string
}
