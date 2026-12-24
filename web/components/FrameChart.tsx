"use client";
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function FrameChart({ scores, times }: { scores: number[]; times?: (number | null)[] }) {
  const hasTimes = !!times && times.length === scores.length && times.every((t) => t !== null);
  const data = scores.map((s, i) => ({ x: hasTimes ? (times![i] as number) : i + 1, score: s }));
  return (
    <div className="h-64 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 8, bottom: 16, left: 0 }}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="x" type="number" domain={["dataMin", "dataMax"]}
            label={{ value: hasTimes ? "Seconds" : "Frame", position: "insideBottom", offset: -8 }} />
          <YAxis domain={[0, 1]} />
          <Tooltip />
          <ReferenceLine y={0.5} stroke="#888" strokeDasharray="6 4" />
          <Line type="monotone" dataKey="score" name="Fake score" stroke="#dc2626" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}