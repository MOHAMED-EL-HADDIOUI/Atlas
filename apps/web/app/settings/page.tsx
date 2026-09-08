import { Card, PageHead } from "../../components/ui";

export default function Settings() {
  return (
    <div style={{ maxWidth: 760 }}>
      <PageHead eyebrow="Manage" title="Settings" lede="Fewer knobs, better defaults. Appearance lives here; infrastructure lives in config." />
      <Card title="Appearance" sub="Follows your system until you choose" delay={1}>
        <dl className="kv">
          <dt>Theme</dt><dd>Toggle in the sidebar — light, dark, or system default.</dd>
          <dt>Motion</dt><dd>Honors your OS reduced-motion setting automatically.</dd>
          <dt>Transparency</dt><dd>Frosted surfaces solidify when reduced transparency is set.</dd>
        </dl>
      </Card>
      <Card title="Safety model" sub="How Atlas stays trustworthy" delay={2}>
        <dl className="kv">
          <dt>AI proposes</dt><dd>Typed artifacts with evidence and confidence.</dd>
          <dt>Systems decide</dt><dd>SQL, schema, policy, cost and dry-run gates.</dd>
          <dt>Humans approve</dt><dd>Destructive, breaking or PII-touching changes.</dd>
        </dl>
      </Card>
    </div>
  );
}
