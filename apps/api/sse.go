package main

import (
	"fmt"
	"net/http"
	"sync"
)

// SSE hub for real-time run/incident updates (§27). Events come from actual
// backend state changes published via hpublish by the handlers.
type hub struct {
	mu   sync.Mutex
	subs map[chan string]bool
}

var sh = &hub{subs: map[chan string]bool{}}

func hpublish(runID string, v map[string]any) {
	msg := fmt.Sprintf(`{"run_id":%q,"state":%q}`, runID, v["state"])
	sh.mu.Lock()
	defer sh.mu.Unlock()
	for c := range sh.subs {
		select {
		case c <- msg:
		default:
		}
	}
}

func sseStream(w http.ResponseWriter, r *http.Request) {
	fl, ok := w.(http.Flusher)
	if !ok {
		write(w, map[string]string{"code": "UNSUPPORTED", "message": "no streaming"}, 500)
		return
	}
	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Connection", "keep-alive")
	ch := make(chan string, 16)
	sh.mu.Lock()
	sh.subs[ch] = true
	sh.mu.Unlock()
	defer func() {
		sh.mu.Lock()
		delete(sh.subs, ch)
		sh.mu.Unlock()
	}()
	fmt.Fprintf(w, "data: {\"connected\":true}\n\n")
	fl.Flush()
	for {
		select {
		case <-r.Context().Done():
			return
		case m := <-ch:
			fmt.Fprintf(w, "data: %s\n\n", m)
			fl.Flush()
		}
	}
}
