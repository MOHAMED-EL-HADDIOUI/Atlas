"""Flink DataStream sketch: side-output quarantine for invalid rows, checkpoints enabled."""
JOB = """
StreamExecutionEnvironment env = StreamExecutionEnvironment.getExecutionEnvironment();
env.enableCheckpointing(60000);
SingleOutputStreamOperator<Row> main = src.process(new QuarantineSplit()); // amount<0 -> side output
main.getSideOutput(QUARANTINE).addSink(icebergQuarantine);
main.addSink(icebergSilver);
"""
