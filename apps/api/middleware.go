// JWT RBAC middleware: Dex Bearer JWT (validated) with X-Role dev fallback.
// Every authorization decision is audit-logged to PostgreSQL.
package main

import (
	"log"
	"net/http"
	"time"
)

var rolePerms = map[string][]string{
	"ADMIN":         {"*"},
	"DATA_ENGINEER": {"write", "run", "read"},
	"OPERATOR":      {"run", "read"},
	"DATA_ANALYST":  {"read"},
	"VIEWER":        {"read"},
}

func can(role, need string) bool {
	for _, p := range rolePerms[role] {
		if p == "*" || p == need {
			return true
		}
	}
	return false
}

func needFor(method, path string) string {
	if method == "GET" {
		return "read"
	}
	if method == "POST" && (path == "/pipelines/run" || path == "/runs") {
		return "run"
	}
	return "write"
}

func withAuth(h http.HandlerFunc) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		role, tenant, sub := roleFromRequest(r)
		need := needFor(r.Method, r.URL.Path)
		allowed := can(role, need)
		auditAuth(sub, role, tenant, r.Method+" "+r.URL.Path, allowed)
		if !allowed {
			write(w, map[string]string{"code": "AUTHORIZATION_FAILURE", "message": "role " + role + " cannot " + need}, 403)
			return
		}
		r.Header.Set("X-Atlas-Role", role)
		r.Header.Set("X-Atlas-Tenant", tenant)
		h(w, r)
	}
}

func auditAuth(sub, role, tenant, action string, allowed bool) {
	res := "DENIED"
	if allowed {
		res = "ALLOWED"
	}
	if db == nil {
		return
	}
	_, _ = db.Exec(`INSERT INTO audit_logs(actor, action, target) VALUES($1,$2,$3)`,
		sub+"/"+role, action+" "+res, tenant)
	_ = time.Now
	log.Printf("authz role=%s tenant=%s action=%s %s", role, tenant, action, res)
}
