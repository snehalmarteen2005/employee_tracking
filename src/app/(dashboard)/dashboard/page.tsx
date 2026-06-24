"use client";

import React, { useState, useEffect } from "react";
import {
  Users,
  UserCheck,
  UserX,
  Clock,
  Video,
  AlertTriangle,
  Activity,
  Loader2,
} from "lucide-react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import { StatCard } from "@/components/ui/StatCard";
import { Badge } from "@/components/ui/Badge";
import { ReportService } from "@/services/report.service";
import { apiGet } from "@/lib/api-client";
import { cn } from "@/lib/utils";

const COLORS = ["#6366f1", "#8b5cf6", "#a78bfa", "#c4b5fd", "#818cf8", "#7c3aed", "#4f46e5", "#4338ca"];

export default function DashboardPage() {
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [videos, setVideos] = useState<any[]>([]);
  const [selectedVideoId, setSelectedVideoId] = useState<string>("");

  useEffect(() => {
    const fetchVideos = async () => {
      try {
        const res = await apiGet<any>('/videos/');
        if (res && res.items) {
          setVideos(res.items.filter((v: any) => v.status === 'completed'));
        }
      } catch(e) {
        console.error(e);
      }
    };
    fetchVideos();
  }, []);

  useEffect(() => {
    const fetchStats = async () => {
      setLoading(true);
      try {
        const data = await ReportService.getDashboardStats(selectedVideoId || undefined);
        setStats(data);
      } catch (err) {
        console.error("Failed to fetch dashboard stats:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, [selectedVideoId]);

  if (loading) {
    return (
      <div className="flex h-96 items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-indigo-500" />
        <span className="ml-3 text-slate-500">Loading dashboard...</span>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="flex h-96 items-center justify-center">
        <p className="text-slate-500">Failed to load dashboard data. Make sure the backend is running.</p>
      </div>
    );
  }

  return (
    <div className="animate-fade-in space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Dashboard</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Overview of today&apos;s employee tracking and attendance analytics.
          </p>
        </div>
        <div className="mt-4 sm:mt-0">
          <select 
            value={selectedVideoId} 
            onChange={(e) => setSelectedVideoId(e.target.value)}
            className="w-full sm:w-64 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-1 focus:ring-indigo-500 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            <option value="">All Videos Today</option>
            {videos.map(v => (
              <option key={v.id} value={v.id}>{v.filename}</option>
            ))}
          </select>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total Employees"
          value={stats.total_employees}
          icon={<Users className="h-5 w-5" />}
          subtitle="Registered in the system"
          trend={{ value: 5, positive: true }}
        />
        <StatCard
          title="Present Today"
          value={stats.present_today}
          icon={<UserCheck className="h-5 w-5" />}
          subtitle={`${stats.total_employees > 0 ? Math.round((stats.present_today / stats.total_employees) * 100) : 0}% attendance`}
          trend={{ value: 2, positive: true }}
        />
        <StatCard
          title="Absent Today"
          value={stats.absent_today}
          icon={<UserX className="h-5 w-5" />}
          subtitle="Not detected on premises"
          trend={{ value: 8, positive: false }}
        />
        <StatCard
          title="Avg. Hours Worked"
          value={`${stats.average_hours}h`}
          icon={<Clock className="h-5 w-5" />}
          subtitle="Across all employees"
          trend={{ value: 3, positive: true }}
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Weekly Attendance Trend */}
        <div className="col-span-2 rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h2 className="mb-4 text-base font-semibold text-slate-800 dark:text-slate-200">
            Weekly Attendance Trend
          </h2>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={stats.weekly_trend} barGap={4}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
              <XAxis dataKey="day" tick={{ fontSize: 12, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fontSize: 12, fill: "#94a3b8" }} axisLine={false} tickLine={false} />
              <Tooltip
                contentStyle={{
                  borderRadius: "12px",
                  border: "1px solid #e2e8f0",
                  boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.05)",
                  fontSize: "13px",
                }}
              />
              <Bar dataKey="present" fill="#6366f1" radius={[6, 6, 0, 0]} name="Present" />
              <Bar dataKey="absent" fill="#f87171" radius={[6, 6, 0, 0]} name="Absent" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Department Breakdown Pie */}
        <div className="rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h2 className="mb-4 text-base font-semibold text-slate-800 dark:text-slate-200">
            Department Breakdown
          </h2>
          {stats.department_breakdown.length > 0 ? (
            <>
              <ResponsiveContainer width="100%" height={200}>
                <PieChart>
                  <Pie
                    data={stats.department_breakdown}
                    dataKey="present"
                    nameKey="department"
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={80}
                    paddingAngle={3}
                    stroke="none"
                  >
                    {stats.department_breakdown.map((_: any, i: number) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{ borderRadius: "12px", border: "1px solid #e2e8f0", fontSize: "13px" }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div className="mt-2 grid grid-cols-2 gap-1">
                {stats.department_breakdown.map((d: any, i: number) => (
                  <div key={d.department} className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400">
                    <span className="h-2 w-2 rounded-full" style={{ backgroundColor: COLORS[i % COLORS.length] }} />
                    {d.department}
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p className="text-center text-sm text-slate-400 py-12">No department data yet. Upload and process a video to see results.</p>
          )}
        </div>
      </div>

      {/* Bottom Row: Quick Stats + Recent Activity */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Quick Stats */}
        <div className="rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h2 className="mb-4 text-base font-semibold text-slate-800 dark:text-slate-200">
            Quick Stats
          </h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-amber-50 text-amber-600 dark:bg-amber-900/30 dark:text-amber-400">
                  <AlertTriangle className="h-4 w-4" />
                </div>
                <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Late Arrivals</span>
              </div>
              <span className="text-lg font-bold text-slate-900 dark:text-white">{stats.late_arrivals}</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-50 text-emerald-600 dark:bg-emerald-900/30 dark:text-emerald-400">
                  <Video className="h-4 w-4" />
                </div>
                <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Videos Processed</span>
              </div>
              <span className="text-lg font-bold text-slate-900 dark:text-white">{stats.videos_processed}</span>
            </div>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600 dark:bg-indigo-900/30 dark:text-indigo-400">
                  <Activity className="h-4 w-4" />
                </div>
                <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Avg. Hours</span>
              </div>
              <span className="text-lg font-bold text-slate-900 dark:text-white">{stats.average_hours}h</span>
            </div>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="col-span-2 rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h2 className="mb-4 text-base font-semibold text-slate-800 dark:text-slate-200">
            Recent Activity
          </h2>
          <div className="space-y-3">
            {stats.recent_activity.length > 0 ? (
              stats.recent_activity.map((act: any, i: number) => (
                <div
                  key={i}
                  className="flex items-center justify-between rounded-xl bg-slate-50/70 px-4 py-3 transition-colors hover:bg-slate-100 dark:bg-slate-800/50 dark:hover:bg-slate-700/50"
                >
                  <div className="flex items-center gap-3">
                    <div className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-br from-indigo-500 to-violet-600 text-[10px] font-bold text-white">
                      {act.employee_name
                        .split(" ")
                        .map((n: string) => n[0])
                        .join("")}
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-700 dark:text-slate-300">
                        {act.employee_name}
                      </p>
                      <p className="text-xs text-slate-400 dark:text-slate-500">
                        {act.event} • {act.zone}
                      </p>
                    </div>
                  </div>
                  <span className="text-xs font-medium text-slate-500 dark:text-slate-400">{act.time}</span>
                </div>
              ))
            ) : (
              <p className="py-8 text-center text-sm text-slate-400">No recent activity. Upload and process a video to see tracking events.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
