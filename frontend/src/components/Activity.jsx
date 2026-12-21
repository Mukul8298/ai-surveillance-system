import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { useData } from "../hooks/useData";
import LoadingSpinner from "./LoadingSpinner";
export default function Activity({ period, title }) {
  const [data, error] = useData("/analytics/" + period, 6000);
  return (
    <section className="panel min-w-0">
      <h2>{title}</h2>
      {!data || error ? (
        <LoadingSpinner error={error} />
      ) : !data.some((item) => item.value) ? (
        <div className="empty">No events in this period</div>
      ) : (
        <ResponsiveContainer width="100%" height={210}>
          <BarChart
            data={data}
            margin={{ top: 20, right: 8, left: -20, bottom: 0 }}
          >
            <CartesianGrid
              vertical={false}
              stroke="#263548"
              strokeDasharray="3 5"
            />
            <XAxis
              dataKey="label"
              tickFormatter={(label) =>
                label.length === 10 ? label.slice(5) : label
              }
              tickLine={false}
              axisLine={false}
              minTickGap={14}
            />
            <YAxis allowDecimals={false} axisLine={false} tickLine={false} />
            <Tooltip
              cursor={{ fill: "#1c2b3c" }}
              contentStyle={{
                background: "#101e2c",
                border: "1px solid #304456",
                borderRadius: 10,
              }}
            />
            <Bar
              dataKey="value"
              name="Events"
              fill="#28d6bd"
              maxBarSize={44}
              radius={[5, 5, 0, 0]}
              isAnimationActive={false}
            >
              {data.map((item, i) => (
                <Cell
                  key={i}
                  fill={
                    period === "objects" || period === "types"
                      ? ["#30d4b8", "#7ca9ff", "#ffbd6d", "#c499ff", "#f18da3"][
                          i
                        ]
                      : "#30d4b8"
                  }
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </section>
  );
}
