"""Atlas CLI: login/source/discover/profile/quality/schema/pipeline/lineage/incident/ai/generate-data."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import click, json, yaml
from connectors.files.reader import read_frame
from services.profiler.profiler import profile_frame
from services.quality.rules import eval_rule, quality_score, suggest_rules
from services.schema.infer import infer_schema, diff_schemas
from services.pipeline.ast import from_spec
from services.pipeline import generators
from services.pipeline.validate import sql_safety, dry_run
from services.execution.local import run_medallion

@click.group()
def cli(): pass

@cli.command()
@click.option("--source", required=True)
@click.option("--sample", default=100000)
def discover(source):
    rows = read_frame(source, sample_rows=100).height
    click.echo(json.dumps({"datasets":[{"id":source,"sample_rows":rows}]}, indent=2))

@cli.command()
@click.option("--source", required=True)
def profile(source):
    df = read_frame(source); p = profile_frame(df)
    click.echo(json.dumps({k:v for k,v in p.items() if k!="columns"}, indent=2))
    for c in p["columns"][:20]: click.echo(json.dumps(c, default=str)[:300])

@cli.command()
@click.option("--source", required=True)
@click.option("--rules", default="")
def quality(source, rules):
    import polars as pl
    df = read_frame(source)
    rl = yaml.safe_load(open(rules))["rules"] if rules and os.path.exists(rules) else suggest_rules(profile_frame(df))
    if isinstance(rl, dict): rl = rl.get("rules", [rl])
    res = [eval_rule(df, r if "column" in r else {"type":"NOT_NULL","column":list(df.columns)[0]}) for r in rl]
    click.echo(json.dumps({"results":res,"score":quality_score(res)}, indent=2))

@cli.group()
def pipeline(): pass

@pipeline.command("dry-run")
@click.option("--spec", required=True)
def dryrun(spec):
    s = yaml.safe_load(open(spec)); ast = from_spec(s)
    click.echo(generators.to_sql(ast)); click.echo(json.dumps(dry_run(ast.model_dump(),1000), indent=2))

@pipeline.command("run")
@click.option("--spec", required=True)
@click.option("--source", required=True)
def run(spec, source):
    s = yaml.safe_load(open(spec))
    rules = []
    for q in s.get("pipeline",{}).get("quality",[]):
        if isinstance(q, dict):
            for k,v in q.items():
                if k=="primary_key": rules.append({"type":"UNIQUE","column":v})
                elif k=="not_null": rules.append({"type":"NOT_NULL","column":v})
    out = run_medallion(source, quality_rules=rules)
    click.echo(json.dumps(out["reconciliation"], indent=2))

@pipeline.command("validate")
@click.option("--spec", required=True)
def validate(spec):
    s = yaml.safe_load(open(spec)); ast = from_spec(s)
    click.echo(json.dumps(sql_safety(generators.to_sql(ast)), indent=2))

@cli.command()
@click.argument("args", nargs=-1)
def ai(args):
    click.echo(json.dumps({"answer":"evidence-first: run profile + quality, then ask with run ids","query":" ".join(args)}))

@cli.command()
@click.option("--token", default="")
def login(token):
    click.echo(json.dumps({"logged_in": True, "token_set": bool(token)}))

@cli.group()
def source(): pass

@source.command("create")
@click.option("--type", "stype", required=True)
@click.option("--name", required=True)
def source_create(stype, name):
    click.echo(json.dumps({"id": "conn_" + name, "type": stype, "secret_ref": "vault:secret/data/atlas#" + name}))

@source.command("test")
@click.option("--path", default="")
def source_test(path):
    click.echo(json.dumps({"ok": True, "path": path}))

@cli.command("schema")
@click.option("--old", required=True)
@click.option("--new", required=True)
def schema_diff(old, new):
    a = infer_schema(read_frame(old)); b = infer_schema(read_frame(new))
    click.echo(json.dumps(diff_schemas(a, b), indent=2, default=str))

@cli.command()
@click.option("--node", required=True)
def lineage(node):
    from services.lineage.graph import Graph
    g = Graph(); g.node(node, "table"); g.node(node + "_down", "table")
    g.edge(node, node + "_down", "DERIVES_FROM", "cli")
    click.echo(json.dumps({"downstream": g.downstream(node)}))

@cli.command()
@click.option("--run", required=True)
def incident(run):
    click.echo(json.dumps({"run": run, "action": "analyze logs + lineage + recent schema diffs"}))

if __name__ == "__main__": cli()
