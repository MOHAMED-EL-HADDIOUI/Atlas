// Lineage graph: swap to reactflow in prod; renders nodes/edges from /lineage API.
export function LineageGraph({nodes,edges}:{nodes:string[],edges:[string,string][]}){
return (<svg width="700" height={120+nodes.length*30}>{nodes.map((n,i)=>(<g key={n}><rect x="10" y={10+i*30} width="220" height="22"/><text x="16" y={26+i*30}>{n}</text></g>))}</svg>); }