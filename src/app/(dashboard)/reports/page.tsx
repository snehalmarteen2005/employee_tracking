"use client";

import React, { useState, useEffect } from "react";
import { Download, Calendar as CalendarIcon, Filter, Loader2 } from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  LineChart,
  Line,
} from "recharts";
import { StatCard } from "@/components/ui/StatCard";
import { Badge } from "@/components/ui/Badge";
import { ReportService } from "@/services/report.service";

export default function ReportsPage() {
  const [activeTab, setActiveTab] = useState<"daily" | "weekly">("daily");
  const [dailyReport, setDailyReport] = useState<any>(null);
  const [weeklyReport, setWeeklyReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [dailyData, weeklyData] = await Promise.all([
          ReportService.getDailyReports(),
          ReportService.getWeeklySummaries(),
        ]);
        setDailyReport(dailyData[0] || null);
        setWeeklyReport(weeklyData[0] || null);
      } catch (err) {
        console.error("Failed to fetch reports:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="flex h-96 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-indigo-500" />
        <span className="ml-3 text-slate-500">Loading reports...</span>
      </div>
    );
  }

  return (
    <div className="animate-fade-in space-y-6">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Reports & Analytics</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Export and analyze employee attendance trends.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => ReportService.exportCSV()}
            className="flex h-10 items-center gap-2 rounded-xl bg-indigo-600 px-4 text-sm font-medium text-white shadow-sm transition-all hover:bg-indigo-700 hover:shadow-indigo-500/20"
          >
            <Download className="h-4 w-4" /> Export CSV
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1 border-b border-slate-200 dark:border-slate-700">
        <button
          onClick={() => setActiveTab("daily")}
          className={`border-b-2 px-4 py-2.5 text-sm font-medium transition-colors ${
            activeTab === "daily"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300"
          }`}
        >
          Daily Reports
        </button>
        <button
          onClick={() => setActiveTab("weekly")}
          className={`border-b-2 px-4 py-2.5 text-sm font-medium transition-colors ${
            activeTab === "weekly"
              ? "border-indigo-600 text-indigo-600 dark:border-indigo-400 dark:text-indigo-400"
              : "border-transparent text-slate-500 hover:text-slate-700 dark:text-slate-400 dark:hover:text-slate-300"
          }`}
        >
          Weekly Analytics
        </button>
      </div>

      {activeTab === "daily" && dailyReport && (
        <div className="space-y-6 animate-fade-in">
          {/* Summary Cards */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              title="Date"
              value={dailyReport.date}
              icon={<CalendarIcon className="h-5 w-5" />}
            />
            <StatCard
              title="Attendance Rate"
              value={`${dailyReport.total_employees > 0 ? Math.round((dailyReport.present / dailyReport.total_employees) * 100) : 0}%`}
              icon={<BarChart className="h-5 w-5" />}
              subtitle={`${dailyReport.present}/${dailyReport.total_employees} present`}
            />
            <StatCard
              title="Late Arrivals"
              value={dailyReport.late_arrivals}
              icon={<LineChart className="h-5 w-5" />}
            />
            <StatCard
              title="Early Departures"
              value={dailyReport.early_departures}
              icon={<LineChart className="h-5 w-5" />}
            />
          </div>

          {/* Daily Table */}
          <div className="overflow-hidden rounded-2xl border border-slate-200/60 bg-white shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
            <div className="border-b border-slate-100 p-4 dark:border-slate-700/50">
              <h3 className="font-semibold text-slate-800 dark:text-slate-200">Daily Attendance Log</h3>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-slate-50/80 dark:bg-slate-800/50">
                    <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Employee</th>
                    <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Code</th>
                    <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Entry Time</th>
                    <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Exit Time</th>
                    <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Hours</th>
                    <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-700/50">
                  {dailyReport.records.length > 0 ? (
                    dailyReport.records.map((rec: any, i: number) => (
                      <tr key={i} className="transition-colors hover:bg-slate-50/80 dark:hover:bg-slate-700/30">
                        <td className="whitespace-nowrap px-6 py-4 font-medium text-slate-800 dark:text-slate-200">{rec.name}</td>
                        <td className="whitespace-nowrap px-6 py-4 font-mono text-xs text-slate-600 dark:text-slate-400">{rec.employee_code}</td>
                        <td className="whitespace-nowrap px-6 py-4 font-mono text-xs text-slate-600 dark:text-slate-400">{rec.entry}</td>
                        <td className="whitespace-nowrap px-6 py-4 font-mono text-xs text-slate-600 dark:text-slate-400">{rec.exit}</td>
                        <td className="whitespace-nowrap px-6 py-4 text-slate-600 dark:text-slate-400">{rec.hours}h</td>
                        <td className="whitespace-nowrap px-6 py-4">
                          <Badge variant={rec.status === "present" ? "success" : "danger"}>{rec.status}</Badge>
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={6} className="px-6 py-12 text-center text-sm text-slate-400">
                        No attendance records for today. Upload and process a video to generate attendance data.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {activeTab === "weekly" && weeklyReport && (
        <div className="space-y-6 animate-fade-in">
          {/* Trend Chart */}
          <div className="rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
            <h3 className="mb-4 font-semibold text-slate-800 dark:text-slate-200">Weekly Attendance Trend</h3>
            {weeklyReport.daily_breakdown && weeklyReport.daily_breakdown.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={weeklyReport.daily_breakdown}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                  <XAxis dataKey="day" tick={{ fontSize: 12, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 12, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ borderRadius: "12px", border: "1px solid #e2e8f0" }} />
                  <Line type="monotone" dataKey="present" stroke="#6366f1" strokeWidth={3} dot={{ r: 4, fill: "#6366f1" }} activeDot={{ r: 6 }} />
                  <Line type="monotone" dataKey="absent" stroke="#f87171" strokeWidth={3} dot={{ r: 4, fill: "#f87171" }} activeDot={{ r: 6 }} />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="py-12 text-center text-sm text-slate-400">No weekly data yet.</p>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
            <h3 className="mb-4 font-semibold text-slate-800 dark:text-slate-200">Week of {weeklyReport.week_start}</h3>
            <div className="space-y-3">
              <div className="flex justify-between border-b border-slate-100 pb-2 dark:border-slate-700/50">
                <span className="text-sm text-slate-500 dark:text-slate-400">Avg Attendance Rate</span>
                <span className="font-medium text-slate-800 dark:text-slate-200">{weeklyReport.average_attendance_rate}%</span>
              </div>
              <div className="flex justify-between border-b border-slate-100 pb-2 dark:border-slate-700/50">
                <span className="text-sm text-slate-500 dark:text-slate-400">Avg Hours/Day</span>
                <span className="font-medium text-slate-800 dark:text-slate-200">{weeklyReport.average_hours_per_day}h</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-slate-500 dark:text-slate-400">Working Days with Data</span>
                <span className="font-medium text-slate-800 dark:text-slate-200">{weeklyReport.total_working_days}</span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
