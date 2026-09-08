"""Python SDK (declarative builder; YAML remains canonical)."""
import yaml
class Pipeline:
    def __init__(self,name): self.d={"pipeline":{"name":name,"transformations":[],"quality":[]}}
    def source(self,uri): self.d["pipeline"]["source"]={"uri":uri}; return self
    def profile(self): return self
    def quality(self,*rules): self.d["pipeline"]["quality"]+=list(rules); return self
    def transform(self,*ops): self.d["pipeline"]["transformations"]+=list(ops); return self
    def publish(self,path): open(path,"w").write(yaml.safe_dump(self.d)); return path
def pipeline(name): return Pipeline(name)
def health_score(parts): return round(100*sum(parts.values())/len(parts),1)
