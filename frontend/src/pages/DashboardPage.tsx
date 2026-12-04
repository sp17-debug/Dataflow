import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Card, EmptyState, PageHeader, StatusBadge, formatBytes, formatNumber } from "../components/ui";
import { apiGet, apiSend } from "../lib/api";
import type {
  ConcurrentRun,
  DashboardStats,
  RowsByDay,
  RunsByDay,
  SourceHealthListResponse,
  WarehouseSummary,
} from "../types";

const CHART_COLORS = {
  primary: "#6366f1", // indigo-500
  success: "#10b981", // emerald-500
  danger: "#f43f5e", // rose-500
  secondary: "#0ea5e9", // sky-500
  muted: "#94a3b8", // slate-400
};

function formatDay(day: string): string {
  return new Date(day).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}

function formatTime(isoStr: string | null | undefined): string {
  if (!isoStr) return "—";
  return new Date(isoStr).toLocaleTimeString(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

function StatTile({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <Card>
      <p className="text-sm font-medium text-slate-500">{label}</p>
      <p className="mt-1 text-3xl font-bold tracking-tight">{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-400">{hint}</p>}
    </Card>
  );
}

function ChartCard({
  title,
  children,
  empty,
}: {
  title: string;
  children: React.ReactNode;
  empty: boolean;
}) {
  return (
    <Card>
      <h2 className="mb-4 text-sm font-semibold text-slate-700">{title}</h2>
      {empty ? (
        <EmptyState
          title="No data yet"
          hint="Upload a dataset and let the pipeline run to populate this chart."
        />
      ) : (
        <div className="h-64">{children}</div>
      )}
    </Card>
  );
}

export default function DashboardPage() {
  const queryClient = useQueryClient();
  const [simulateFail, setSimulateFail] = useState(false);

  // Existing overview queries
  const stats = useQuery({
    queryKey: ["dashboard", "stats"],
    queryFn: () => apiGet<DashboardStats>("/dashboard/stats"),
    refetchInterval: 15_000,
  });
  const runsByDay = useQuery({
    queryKey: ["dashboard", "runs-by-day"],
    queryFn: () => apiGet<RunsByDay[]>("/dashboard/runs-by-day?days=14"),
    refetchInterval: 30_000,
  });
  const rowsByDay = useQuery({
    queryKey: ["dashboard", "rows-by-day"],
    queryFn: () => apiGet<RowsByDay[]>("/dashboard/rows-by-day?days=14"),
    refetchInterval: 30_000,
  });
  const warehouse = useQuery({
    queryKey: ["dashboard", "warehouse"],
    queryFn: () => apiGet<WarehouseSummary>("/dashboard/warehouse-summary"),
    refetchInterval: 30_000,
  });

  // Concurrent Ingestion & Source Health queries
  const sourceHealth = useQuery({
    queryKey: ["sources", "health"],
    queryFn: () => apiGet<SourceHealthListResponse>("/sources/health"),
    refetchInterval: 4_000,
  });

  const concurrentRuns = useQuery({
    queryKey: ["ingestion", "runs"],
    queryFn: () => apiGet<ConcurrentRun[]>("/ingestion/runs?limit=5"),
    refetchInterval: 4_000,
  });

  const runMutation = useMutation({
    mutationFn: (body: { simulate_failure?: Record<string, boolean> }) =>
      apiSend<ConcurrentRun>("POST", "/ingestion/run-all", body),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["sources", "health"] });
      queryClient.invalidateQueries({ queryKey: ["ingestion", "runs"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const handleRunAll = () => {
    runMutation.mutate({
      simulate_failure: simulateFail ? { payments_api: true } : {},
    });
  };

  const s = stats.data;
  const sources = sourceHealth.data?.sources ?? [];
  const latestRun = concurrentRuns.data?.[0];

  // Calculate sequential sum of durations vs concurrent wall-clock duration
  let sequentialDurationMs = 0;
  if (latestRun?.source_metrics) {
    Object.values(latestRun.source_metrics).forEach((m) => {
      sequentialDurationMs += m.duration_ms || 0;
    });
  }

  return (
    <div className="space-y-8">
      {/* ---------------------------------------------------- SECTION: CONCURRENT INGESTION */}
      <div className="rounded-2xl border border-indigo-100 bg-gradient-to-b from-indigo-50/50 via-white to-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-indigo-100/60 pb-5">
          <div>
            <div className="flex items-center gap-2">
              <span className="flex h-2.5 w-2.5 rounded-full bg-indigo-600 animate-pulse" />
              <h2 className="text-xl font-bold text-slate-900">
                Concurrent Data Ingestion Pipeline
              </h2>
            </div>
            <p className="mt-1 text-sm text-slate-500">
              High-throughput parallel ingestion across 3 external mock APIs using Python{" "}
              <code className="rounded bg-indigo-50 px-1 py-0.5 font-mono text-xs text-indigo-700">
                asyncio.gather(..., return_exceptions=True)
              </code>
            </p>
          </div>

          <div className="flex items-center gap-3">
            <label className="flex items-center gap-2 text-xs font-medium text-slate-600 cursor-pointer select-none bg-white px-3 py-2 rounded-lg border border-slate-200 hover:border-slate-300">
              <input
                type="checkbox"
                checked={simulateFail}
                onChange={(e) => setSimulateFail(e.target.checked)}
                className="rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
              />
              Simulate Failure (Payments API)
            </label>

            <button
              type="button"
              disabled={runMutation.isPending}
              onClick={handleRunAll}
              className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-indigo-500 disabled:opacity-50 transition-colors"
            >
              {runMutation.isPending ? (
                <>
                  <svg className="h-4 w-4 animate-spin text-white" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
                  </svg>
                  Running Concurrent Ingestion...
                </>
              ) : (
                <>
                  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                    <path strokeLinecap="round" strokeLinejoin="round" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  Run All Sources
                </>
              )}
            </button>
          </div>
        </div>

        {/* SUBSECTION: SOURCE HEALTH STATUS */}
        <div className="mt-5">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Mock Source Health & Status (Live Polling)
            </h3>
            <span className="text-xs text-slate-400">
              Auto-refreshes every 4s
            </span>
          </div>

          <div className="mt-3 grid grid-cols-1 gap-4 md:grid-cols-3">
            {sources.length === 0 ? (
              <div className="col-span-3 py-4 text-center text-sm text-slate-400">
                Loading source health...
              </div>
            ) : (
              sources.map((src) => (
                <div
                  key={src.source_id}
                  className="relative rounded-xl border border-slate-200 bg-white p-4 shadow-sm hover:border-slate-300 transition-all"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="font-semibold text-slate-900">{src.name}</p>
                      <p className="text-xs font-mono text-slate-400">{src.source_id}</p>
                    </div>
                    <StatusBadge status={src.status} />
                  </div>

                  <div className="mt-3 grid grid-cols-2 gap-2 border-t border-slate-100 pt-3 text-xs">
                    <div>
                      <span className="text-slate-400">Response time:</span>
                      <p className="font-medium text-slate-700">
                        {src.response_time_ms > 0 ? `${src.response_time_ms} ms` : "—"}
                      </p>
                    </div>
                    <div>
                      <span className="text-slate-400">Records received:</span>
                      <p className="font-medium text-slate-700">
                        {src.records_received > 0 ? formatNumber(src.records_received) : "0"}
                      </p>
                    </div>
                    <div>
                      <span className="text-slate-400">Last checked:</span>
                      <p className="font-medium text-slate-700">
                        {formatTime(src.last_checked_at)}
                      </p>
                    </div>
                    <div>
                      <span className="text-slate-400">Last success:</span>
                      <p className="font-medium text-slate-700">
                        {formatTime(src.last_success_at)}
                      </p>
                    </div>
                  </div>

                  {src.error_message && (
                    <div className="mt-2 rounded bg-rose-50 p-2 text-xs text-rose-700">
                      {src.error_message}
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* SUBSECTION: LATEST CONCURRENT RUN METRICS */}
        {latestRun && (
          <div className="mt-6 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
              <div className="flex items-center gap-3">
                <h3 className="text-sm font-semibold text-slate-800">
                  Latest Ingestion Run:
                </h3>
                <span className="font-mono text-xs text-slate-500">{latestRun.id}</span>
                <StatusBadge status={latestRun.status} />
              </div>
              <div className="text-xs text-slate-500">
                Started: <span className="font-medium text-slate-700">{formatTime(latestRun.started_at)}</span>
                {latestRun.completed_at && (
                  <> · Finished: <span className="font-medium text-slate-700">{formatTime(latestRun.completed_at)}</span></>
                )}
              </div>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4">
              <div className="rounded-lg bg-slate-50 p-3">
                <span className="text-xs font-medium text-slate-500">Records Received</span>
                <p className="mt-1 text-2xl font-bold text-slate-900">
                  {formatNumber(latestRun.records_received)}
                </p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <span className="text-xs font-medium text-slate-500">Records Normalized</span>
                <p className="mt-1 text-2xl font-bold text-indigo-600">
                  {formatNumber(latestRun.records_normalized)}
                </p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <span className="text-xs font-medium text-slate-500">Duplicates Removed</span>
                <p className="mt-1 text-2xl font-bold text-amber-600">
                  {formatNumber(latestRun.duplicates_removed)}
                </p>
              </div>
              <div className="rounded-lg bg-slate-50 p-3">
                <span className="text-xs font-medium text-slate-500">Records Persisted</span>
                <p className="mt-1 text-2xl font-bold text-emerald-600">
                  {formatNumber(latestRun.records_persisted)}
                </p>
              </div>
            </div>

            {/* VISUAL CONCURRENCY TIMELINE */}
            {latestRun.source_metrics && Object.keys(latestRun.source_metrics).length > 0 && (
              <div className="mt-5 border-t border-slate-100 pt-4">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-600">
                    Source Execution Overlap & Concurrency Proof
                  </h4>
                  <div className="flex items-center gap-4 text-xs">
                    <span className="text-slate-500">
                      Sequential Sum: <strong className="text-slate-700">{Math.round(sequentialDurationMs)} ms</strong>
                    </span>
                    <span className="text-indigo-600 font-semibold">
                      Concurrent Wall Clock: <strong>{Math.round(latestRun.duration_ms)} ms</strong>
                    </span>
                    {sequentialDurationMs > 0 && latestRun.duration_ms > 0 && (
                      <span className="rounded bg-emerald-100 px-2 py-0.5 text-xs font-bold text-emerald-800">
                        {Math.round(((sequentialDurationMs - latestRun.duration_ms) / sequentialDurationMs) * 100)}% faster
                      </span>
                    )}
                  </div>
                </div>

                <div className="space-y-2.5">
                  {Object.values(latestRun.source_metrics).map((m) => {
                    const maxMs = Math.max(latestRun.duration_ms, 1);
                    const widthPercent = Math.min(100, Math.max(8, (m.duration_ms / maxMs) * 100));
                    const isSuccess = m.status === "success";

                    return (
                      <div key={m.source_id} className="text-xs">
                        <div className="flex justify-between text-slate-600 mb-1">
                          <span className="font-medium">{m.source_name}</span>
                          <span className="font-mono">
                            {m.duration_ms} ms · {m.records_received} rows · {m.status}
                          </span>
                        </div>
                        <div className="h-3 w-full rounded-full bg-slate-100 overflow-hidden">
                          <div
                            className={`h-full rounded-full transition-all ${
                              isSuccess ? "bg-indigo-500" : "bg-rose-500"
                            }`}
                            style={{ width: `${widthPercent}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        )}

        {/* SUBSECTION: COMPACT RUN HISTORY */}
        {concurrentRuns.data && concurrentRuns.data.length > 0 && (
          <div className="mt-5">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
              Recent Concurrent Ingestion Runs
            </h4>
            <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
              <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="py-2.5 pl-4 pr-3 font-semibold">Run ID</th>
                    <th className="px-3 py-2.5 font-semibold">Status</th>
                    <th className="px-3 py-2.5 font-semibold">Started At</th>
                    <th className="px-3 py-2.5 font-semibold">Duration</th>
                    <th className="px-3 py-2.5 font-semibold">Received</th>
                    <th className="px-3 py-2.5 font-semibold">Deduped</th>
                    <th className="px-3 py-2.5 font-semibold">Persisted</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-600">
                  {concurrentRuns.data.map((r) => (
                    <tr key={r.id} className="hover:bg-slate-50/50">
                      <td className="py-2 pl-4 pr-3 font-mono text-slate-900">{r.id.slice(0, 8)}...</td>
                      <td className="px-3 py-2"><StatusBadge status={r.status} /></td>
                      <td className="px-3 py-2">{formatTime(r.started_at)}</td>
                      <td className="px-3 py-2 font-mono">{r.duration_ms} ms</td>
                      <td className="px-3 py-2 font-mono">{formatNumber(r.records_received)}</td>
                      <td className="px-3 py-2 font-mono text-amber-600">{formatNumber(r.duplicates_removed)}</td>
                      <td className="px-3 py-2 font-mono font-semibold text-emerald-600">{formatNumber(r.records_persisted)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>

      {/* ---------------------------------------------------- SECTION: EXISTING OVERVIEW */}
      <div>
        <PageHeader
          title="Overview"
          subtitle="Ingestion activity, pipeline health, and warehouse insights"
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <StatTile
            label="Datasets"
            value={s ? formatNumber(s.total_datasets) : "—"}
            hint={s ? `${s.datasets_ready} ready for analysis` : undefined}
          />
          <StatTile
            label="Pipeline runs"
            value={s ? formatNumber(s.total_runs) : "—"}
            hint={
              s ? `${s.runs_succeeded} succeeded · ${s.runs_failed} failed` : undefined
            }
          />
          <StatTile
            label="Rows processed"
            value={s ? formatNumber(s.rows_processed_total) : "—"}
            hint="Across all pipeline runs"
          />
          <StatTile
            label="Raw storage"
            value={s ? formatBytes(s.storage_bytes) : "—"}
            hint="Object storage, raw zone"
          />
        </div>

        <div className="mt-6 grid grid-cols-1 gap-4 xl:grid-cols-2">
          <ChartCard
            title="Pipeline runs per day (last 14 days)"
            empty={!runsByDay.data || runsByDay.data.length === 0}
          >
            <ResponsiveContainer>
              <BarChart data={runsByDay.data ?? []} barCategoryGap="30%">
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis
                  dataKey="day"
                  tickFormatter={formatDay}
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                />
                <YAxis
                  allowDecimals={false}
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                  width={32}
                />
                <Tooltip labelFormatter={(day) => formatDay(String(day))} />
                <Bar
                  dataKey="success"
                  name="Succeeded"
                  stackId="runs"
                  fill={CHART_COLORS.success}
                  radius={[0, 0, 0, 0]}
                />
                <Bar
                  dataKey="failed"
                  name="Failed"
                  stackId="runs"
                  fill={CHART_COLORS.danger}
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard
            title="Rows processed per day"
            empty={!rowsByDay.data || rowsByDay.data.length === 0}
          >
            <ResponsiveContainer>
              <LineChart data={rowsByDay.data ?? []}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis
                  dataKey="day"
                  tickFormatter={formatDay}
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                />
                <YAxis
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                  width={48}
                  tickFormatter={(v) => formatNumber(Number(v))}
                />
                <Tooltip
                  labelFormatter={(day) => formatDay(String(day))}
                  formatter={(value) => [formatNumber(Number(value)), "Rows"]}
                />
                <Line
                  type="monotone"
                  dataKey="rows"
                  stroke={CHART_COLORS.primary}
                  strokeWidth={2}
                  dot={{ r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard
            title="Warehouse revenue by category"
            empty={
              !warehouse.data || warehouse.data.revenue_by_category.length === 0
            }
          >
            <ResponsiveContainer>
              <BarChart
                data={warehouse.data?.revenue_by_category ?? []}
                layout="vertical"
                margin={{ left: 8 }}
              >
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                <XAxis
                  type="number"
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                  tickFormatter={(v) => `$${formatNumber(Number(v))}`}
                />
                <YAxis
                  type="category"
                  dataKey="category"
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#334155" }}
                  width={110}
                />
                <Tooltip
                  formatter={(value) => [
                    `$${formatNumber(Number(value))}`,
                    "Revenue",
                  ]}
                />
                <Bar dataKey="revenue" fill={CHART_COLORS.primary} radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard
            title="Order revenue by region"
            empty={!warehouse.data || warehouse.data.revenue_by_region.length === 0}
          >
            <ResponsiveContainer>
              <BarChart
                data={warehouse.data?.revenue_by_region ?? []}
                layout="vertical"
                margin={{ left: 8 }}
              >
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                <XAxis
                  type="number"
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                  tickFormatter={(v) => `$${formatNumber(Number(v))}`}
                />
                <YAxis
                  type="category"
                  dataKey="region"
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#334155" }}
                  width={90}
                />
                <Tooltip
                  formatter={(value) => [
                    `$${formatNumber(Number(value))}`,
                    "Revenue",
                  ]}
                />
                <Bar dataKey="revenue" fill={CHART_COLORS.secondary} radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          <ChartCard
            title="Warehouse revenue over time"
            empty={!warehouse.data || warehouse.data.revenue_by_day.length === 0}
          >
            <ResponsiveContainer>
              <LineChart data={warehouse.data?.revenue_by_day ?? []}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis
                  dataKey="day"
                  tickFormatter={formatDay}
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                />
                <YAxis
                  tickLine={false}
                  axisLine={false}
                  tick={{ fontSize: 12, fill: "#64748b" }}
                  width={56}
                  tickFormatter={(v) => `$${formatNumber(Number(v))}`}
                />
                <Tooltip
                  labelFormatter={(day) => formatDay(String(day))}
                  formatter={(value) => [
                    `$${formatNumber(Number(value))}`,
                    "Revenue",
                  ]}
                />
                <Line
                  type="monotone"
                  dataKey="revenue"
                  stroke={CHART_COLORS.success}
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>
      </div>
    </div>
  );
}
