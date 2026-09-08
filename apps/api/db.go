package main

import (
	"database/sql"
	"fmt"

	_ "github.com/lib/pq"
)

var db *sql.DB

func openDB(url string) error {
	var err error
	db, err = sql.Open("postgres", url)
	if err != nil {
		return err
	}
	db.SetMaxOpenConns(10)
	return db.Ping()
}

// checkSchema refuses startup against an incompatible schema in live/prod;
// in local mode it only warns (caller decides).
func checkSchema() error {
	if db == nil {
		return fmt.Errorf("no database connection")
	}
	need := []string{"pipelines", "pipeline_runs", "datasets", "quality_results", "lineage_edges", "incidents"}
	for _, t := range need {
		var n int
		if err := db.QueryRow(`SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name=$1`, t).Scan(&n); err != nil {
			return err
		}
		if n == 0 {
			return fmt.Errorf("missing table %s: run migrations", t)
		}
	}
	return nil
}

func qstr(q string, args ...any) string {
	if db == nil {
		return ""
	}
	var s string
	if err := db.QueryRow(q, args...).Scan(&s); err != nil {
		return ""
	}
	return s
}
