import { Card, PageHead } from "../../components/ui";

export default function Audit() {
  return (
    <div>
      <PageHead eyebrow="Manage" title="Audit log" lede="Every authorization decision, approval and run — who, what, when." />
      <Card title="What Atlas records" delay={1}>
        <dl className="kv">
          <dt>Auth decisions</dt><dd>Role, tenant, action, allow / deny — on every request.</dd>
          <dt>Approvals</dt><dd>Who approved what, when, why — with before / after versions.</dd>
          <dt>Runs</dt><dd>Source, schema, code and model versions for reproducibility.</dd>
          <dt>AI activity</dt><dd>Prompt version, model, input hashes, validation results.</dd>
        </dl>
      </Card>
      <Card title="Retention" sub="Configurable, never hard-coded" delay={2}>
        <dl className="kv">
          <dt>Raw data</dt><dd className="num">90 days</dd>
          <dt>Quality results</dt><dd className="num">1 year</dd>
          <dt>Audit logs</dt><dd className="num">2 years</dd>
          <dt>Pipeline logs</dt><dd className="num">30 days</dd>
        </dl>
      </Card>
    </div>
  );
}
