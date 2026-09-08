package atlas
type Pipeline struct{ Name string }
func New(name string) *Pipeline { return &Pipeline{name} }
