package main

import (
	"database/sql"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"
)

func needDB(w http.ResponseWriter) bool {
	if db == nil {
		write(w, map[string]string{"code": "DEPENDENCY_UNAVAILABLE", "message": "database unavailable"}, 503)
		return false
	}
	return true
}

func registerRoutes(mux *http.ServeMux) {
	mux.HandleFunc("/health", timed("health", health))
	mux.HandleFunc("/ready", timed("ready", ready))
	mux.Handle("/metrics", metricsHandler())
	mux.HandleFunc("POST /connections", timed("create-connection", withAuth(createConnection)))
	mux.HandleFunc("GET /connections", timed("list-connections", withAuth(listConnections)))
	mux.HandleFunc("POST /discover", timed("discover", withAuth(discover)))
	mux.HandleFunc("POST /profile", timed("profile", withAuth(profileStub)))
	mux.HandleFunc("GET /datasets", timed("datasets", withAuth(listDatasets)))
	mux.HandleFunc("GET /datasets/{id}", timed("dataset", withAuth(getDataset)))
	mux.HandleFunc("GET /datasets/{id}/schema", timed("schema", withAuth(datasetSchema)))
	mux.HandleFunc("GET /datasets/{id}/quality", timed("quality", withAuth(datasetQuality)))
	mux.HandleFunc("POST /pipelines", timed("create-pipeline", withAuth(createPipeline)))
	mux.HandleFunc("GET /pipelines", timed("pipelines", withAuth(listPipelines)))
	mux.HandleFunc("POST /pipelines/{id}/run", timed("run", withAuth(runPipeline)))
	mux.HandleFunc("POST /pipelines/{id}/pause", timed("pause", withAuth(setRunState("PAUSED"))))
	mux.HandleFunc("POST /pipelines/{id}/resume", timed("resume", withAuth(setRunState("RUNNING"))))
	mux.HandleFunc("POST /pipelines/{id}/rollback", timed("rollback", withAuth(setRunState("ROLLED_BACK"))))
	mux.HandleFunc("GET /runs", timed("runs", withAuth(listRuns)))
	mux.HandleFunc("GET /runs/{id}", timed("run-get", withAuth(getRun)))
	mux.HandleFunc("GET /lineage", timed("lineage", withAuth(lineage)))
	mux.HandleFunc("GET /incidents", timed("incidents", withAuth(incidents)))
	mux.HandleFunc("POST /ai/analyze", timed("ai-analyze", withAuth(aiAnalyze)))
	mux.HandleFunc("POST /ai/generate-pipeline", timed("ai-generate", withAuth(aiGenerate)))
	mux.HandleFunc("GET /events/stream", timed("sse", withAuth(sseStream)))
	mux.HandleFunc("POST /runs", timed("runs-create", withAuth(createRunLegacy)))
	mux.HandleFunc("/runs/", timed("runs-legacy", withAuth(createRunLegacy)))
}

func timed(route string, h http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		t := time.Now()
		rw := &codeWrap{ResponseWriter: w, code: 200}
		h(rw, r)
		httpDur.WithLabelValues(route, fmt.Sprint(rw.code)).Observe(time.Since(t).Seconds())
	}
}

type codeWrap struct {
	http.ResponseWriter
	code int
}

func (c *codeWrap) WriteHeader(code int) {
	c.code = code
	c.ResponseWriter.WriteHeader(code)
}

func rowsToMaps(rows *sql.Rows) []map[string]any {
	defer rows.Close()
	cols, _ := rows.Columns()
	out := []map[string]any{}
	for rows.Next() {
		vals := make([]any, len(cols))
		ptrs := make([]any, len(cols))
		for i := range vals {
			ptrs[i] = &vals[i]
		}
		if err := rows.Scan(ptrs...); err != nil {
			continue
		}
		m := map[string]any{}
		for i, c := range cols {
			if b, ok := vals[i].([]byte); ok {
				m[c] = string(b)
			} else {
				m[c] = vals[i]
			}
		}
		out = append(out, m)
	}
	return out
}

func createConnection(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	var b struct {
		Type   string            `json:"type"`
		Name   string            `json:"name"`
		Config map[string]string `json:"config"`
	}
	if err := readJSON(r, &b); err != nil || b.Type == "" || b.Name == "" {
		write(w, map[string]string{"code": "VALIDATION_ERROR", "message": "type and name required"}, 422)
		return
	}
	secretRef := "vault:secret/data/atlas/" + b.Name + "#password"
	var id string
	err := db.QueryRow(`INSERT INTO connections(project_id, name, type, secret_ref) VALUES(NULL,$1,$2,$3) RETURNING id`,
		b.Name, b.Type, secretRef).Scan(&id)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	_, _ = db.Exec(`INSERT INTO connection_credentials(connection_id, secret_ref) VALUES($1,$2)
		ON CONFLICT(connection_id) DO UPDATE SET secret_ref=EXCLUDED.secret_ref`, id, secretRef)
	_, _ = produceEvent("atlas.source.events", "SourceCreated",
		map[string]any{"connection_id": id, "type": b.Type}, r.Header.Get("X-Trace-Id"))
	write(w, map[string]string{"id": id, "name": b.Name, "type": b.Type, "secret_ref": secretRef}, 201)
}

func listConnections(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	rows, err := db.Query(`SELECT id::text, name, type FROM connections ORDER BY name LIMIT 100`)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"data": rowsToMaps(rows)}, 200)
}

func discover(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	var b struct {
		ConnectionID string `json:"connection_id"`
	}
	_ = readJSON(r, &b)
	rows, err := db.Query(`SELECT id::text, name FROM datasets ORDER BY name LIMIT 100`)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"datasets": rowsToMaps(rows)}, 200)
}

func profileStub(w http.ResponseWriter, r *http.Request) {
	write(w, map[string]string{"status": "accepted", "note": "profiling runs in atlas-worker via Temporal; poll /runs"}, 202)
}

func listDatasets(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	rows, err := db.Query(`SELECT id::text, name, schema_version FROM datasets ORDER BY name LIMIT 100`)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"data": rowsToMaps(rows)}, 200)
}

func getDataset(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	id := r.PathValue("id")
	row := db.QueryRow(`SELECT id::text, name, schema_version FROM datasets WHERE id::text=$1`, id)
	var did, name string
	var sv any
	if err := row.Scan(&did, &name, &sv); err != nil {
		write(w, map[string]string{"code": "NOT_FOUND", "message": "dataset"}, 404)
		return
	}
	write(w, map[string]any{"id": did, "name": name, "schema_version": sv}, 200)
}

func datasetSchema(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	id := r.PathValue("id")
	rows, err := db.Query(`SELECT definition FROM schema_versions WHERE dataset_id::text=$1 ORDER BY version DESC LIMIT 1`, id)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	m := rowsToMaps(rows)
	if len(m) == 0 {
		write(w, map[string]any{"dataset": id, "columns": []any{}}, 200)
		return
	}
	write(w, m[0], 200)
}

func datasetQuality(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	id := r.PathValue("id")
	rows, err := db.Query(`SELECT score, details, created_at FROM quality_results WHERE dataset_id::text=$1 ORDER BY created_at DESC LIMIT 5`, id)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"data": rowsToMaps(rows)}, 200)
}

func createPipeline(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	var b struct {
		Name string `json:"name"`
		Spec string `json:"spec_yaml"`
	}
	if err := readJSON(r, &b); err != nil || b.Name == "" {
		write(w, map[string]string{"code": "VALIDATION_ERROR", "message": "name required"}, 422)
		return
	}
	var id string
	if err := db.QueryRow(`INSERT INTO pipelines(name, spec_yaml) VALUES($1,$2) RETURNING id::text`, b.Name, b.Spec).Scan(&id); err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	_, _ = db.Exec(`INSERT INTO pipeline_versions(pipeline_id, version, spec_yaml) VALUES($1,1,$2)`, id, b.Spec)
	_, _ = produceEvent("atlas.pipeline.events", "PipelineCreated",
		map[string]any{"pipeline_id": id}, r.Header.Get("X-Trace-Id"))
	write(w, map[string]string{"id": id, "name": b.Name, "state": "DRAFT"}, 201)
}

func listPipelines(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	rows, err := db.Query(`SELECT id::text, name, version FROM pipelines ORDER BY name LIMIT 100`)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"data": rowsToMaps(rows)}, 200)
}

func runPipeline(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	pid := r.PathValue("id")
	key := r.Header.Get("Idempotency-Key")
	if key == "" {
		var b struct {
			IdempotencyKey string `json:"idempotency_key"`
		}
		_ = readJSON(r, &b)
		key = b.IdempotencyKey
	}
	if key == "" {
		key = uuidNew()
	}
	var runID string
	err := db.QueryRow(`INSERT INTO pipeline_runs(pipeline_id, state, run_uid) VALUES($1,'RUNNING',$2)
		ON CONFLICT(run_uid) DO UPDATE SET state='RUNNING' RETURNING id::text`, pid, key).Scan(&runID)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	runsTotal.WithLabelValues(pid).Inc()
	evID, evErr := produceEvent("atlas.pipeline.events", "PipelineStarted",
		map[string]any{"pipeline_id": pid, "run_id": runID}, r.Header.Get("X-Trace-Id"))
	hpublish(runID, map[string]any{"state": "RUNNING", "pipeline": pid})
	degraded := ""
	if evErr != nil {
		degraded = "event transport degraded"
	}
	write(w, map[string]any{"run_id": runID, "state": "RUNNING", "event_id": evID, "degraded": degraded}, 201)
}

func setRunState(state string) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		if !needDB(w) {
			return
		}
		pid := r.PathValue("id")
		_, err := db.Exec(`UPDATE pipeline_runs SET state=$1 WHERE pipeline_id=$2 AND state IN ('RUNNING','FAILED','PAUSED')`, state, pid)
		if err != nil {
			write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
			return
		}
		if state == "FAILED" {
			runsFailed.WithLabelValues(pid).Inc()
		}
		write(w, map[string]string{"pipeline": pid, "state": state}, 200)
	}
}

func listRuns(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	rows, err := db.Query(`SELECT id::text, pipeline_id::text, state, run_uid, attempt FROM pipeline_runs ORDER BY id DESC LIMIT 100`)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"data": rowsToMaps(rows)}, 200)
}

func getRun(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	id := r.PathValue("id")
	rows, err := db.Query(`SELECT id::text, pipeline_id::text, state, run_uid FROM pipeline_runs WHERE id::text=$1 OR run_uid=$1`, id)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	m := rowsToMaps(rows)
	if len(m) == 0 {
		write(w, map[string]string{"code": "NOT_FOUND", "message": "run"}, 404)
		return
	}
	write(w, m[0], 200)
}

func lineage(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	node := r.URL.Query().Get("node")
	q := `SELECT src, dst, kind, run_id::text FROM lineage_edges ORDER BY src LIMIT 500`
	var rows *sql.Rows
	var err error
	if node != "" {
		q = `SELECT src, dst, kind, run_id::text FROM lineage_edges WHERE src=$1 OR dst=$1 LIMIT 500`
		rows, err = db.Query(q, node)
	} else {
		rows, err = db.Query(q)
	}
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"edges": rowsToMaps(rows)}, 200)
}

func incidents(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	rows, err := db.Query(`SELECT id::text, pipeline_id::text, status, root_cause, created_at FROM incidents ORDER BY created_at DESC LIMIT 100`)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]any{"data": rowsToMaps(rows)}, 200)
}

func aiAnalyze(w http.ResponseWriter, r *http.Request) {
	var b struct {
		Query string `json:"query"`
	}
	_ = readJSON(r, &b)
	if strings.TrimSpace(b.Query) == "" {
		write(w, map[string]string{"code": "VALIDATION_ERROR", "message": "query required"}, 422)
		return
	}
	write(w, map[string]any{
		"answer": "evidence-first: query atlas-ai /evidence with run ids (proxied in live UI wiring)",
		"query":  b.Query,
		"tools":  []string{"get_pipeline_run", "get_quality_results", "get_schema_diff", "get_lineage", "get_incidents"},
	}, 200)
}

func aiGenerate(w http.ResponseWriter, r *http.Request) {
	var b struct {
		Goal string `json:"goal"`
	}
	_ = readJSON(r, &b)
	write(w, map[string]any{
		"proposal": "draft only: POST /pipelines to persist after human review",
		"goal":     b.Goal,
		"requires": "human approval for production",
	}, 200)
}

func createRunLegacy(w http.ResponseWriter, r *http.Request) {
	if !needDB(w) {
		return
	}
	var b struct {
		PipelineID string `json:"pipeline_id"`
	}
	_ = readJSON(r, &b)
	key := r.Header.Get("Idempotency-Key")
	if key == "" {
		key = uuidNew()
	}
	var runID string
	err := db.QueryRow(`INSERT INTO pipeline_runs(pipeline_id, state, run_uid) VALUES($1,'RUNNING',$2)
		ON CONFLICT(run_uid) DO UPDATE SET state='RUNNING' RETURNING id::text`, b.PipelineID, key).Scan(&runID)
	if err != nil {
		write(w, map[string]string{"code": "DB_ERROR", "message": err.Error()}, 500)
		return
	}
	write(w, map[string]string{"run_id": runID, "state": "RUNNING"}, 201)
}

var _ = json.Marshal
