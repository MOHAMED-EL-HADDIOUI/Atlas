// TypeScript SDK facade
export function pipeline(name: string){ const spec:any={pipeline:{name,transformations:[],quality:[]}};
  return { source(uri:string){spec.pipeline.source={uri};return this;}, publish(){return spec;} }; }
