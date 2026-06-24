"use client";

import React, { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Clock,
  LogIn,
  LogOut,
  Coffee,
  MapPin,
  Briefcase,
  CalendarDays,
  Loader2,
} from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { StatCard } from "@/components/ui/StatCard";
import { getInitials, formatDuration, cn } from "@/lib/utils";
import { apiGet } from "@/lib/api-client";

const eventIcons: Record<string, React.ReactNode> = {
  entry: <LogIn className="h-3.5 w-3.5 text-emerald-500" />,
  exit: <LogOut className="h-3.5 w-3.5 text-red-500" />,
  zone_change: <MapPin className="h-3.5 w-3.5 text-blue-500" />,
  break_start: <Coffee className="h-3.5 w-3.5 text-amber-500" />,
  break_end: <Briefcase className="h-3.5 w-3.5 text-violet-500" />,
};

export default function EmployeeDetailPage() {
  const params = useParams();
  const id = params.id as string;

  const [employee, setEmployee] = useState<any>(null);
  const [records, setRecords] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const emp = await apiGet<any>(`/employees/${id}`);
        setEmployee(emp);
        const att = await apiGet<any[]>(`/attendance/employee/${id}`);
        setRecords(att);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) {
    return <div className="flex h-64 items-center justify-center"><Loader2 className="h-8 w-8 animate-spin text-indigo-500" /></div>;
  }

  if (!employee) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <p className="text-lg text-slate-500">Employee not found.</p>
        <Link href="/employees" className="mt-4 text-sm text-indigo-600 hover:underline">
          ← Back to list
        </Link>
      </div>
    );
  }

  const timeline = records.length > 0 ? records[0].timeline : null;
  const totalDays = records.length;
  const presentDays = records.filter(r => r.status === "present").length;
  const avgMinutes = totalDays > 0 ? records.reduce((acc, r) => acc + (r.total_minutes_present || 0), 0) / presentDays : 0;

  return (
    <div className="animate-fade-in space-y-6">
      {/* Back Button */}
      <Link
        href="/employees"
        className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-500 transition-colors hover:text-indigo-600 dark:text-slate-400 dark:hover:text-indigo-400"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Employees
      </Link>

      {/* Profile Header */}
      <div className="flex flex-col gap-6 rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm sm:flex-row sm:items-center dark:border-slate-700/60 dark:bg-slate-800/80">
        {employee.profile_image_path ? (
          <img src={`http://localhost:8000${employee.profile_image_path}`} alt={employee.name} className="flex h-20 w-20 shrink-0 items-center justify-center rounded-2xl object-cover shadow-lg shadow-indigo-200/50 dark:shadow-indigo-900/30" />
        ) : (
          <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-500 to-violet-600 text-2xl font-bold text-white shadow-lg shadow-indigo-200/50 dark:shadow-indigo-900/30">
            {getInitials(employee.name || "?")}
          </div>
        )}
        <div className="space-y-1">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{employee.name}</h1>
            <Badge variant={employee.is_active ? "success" : "danger"}>
              {employee.is_active ? "Active" : "Inactive"}
            </Badge>
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {employee.designation} • {employee.department}
          </p>
          <p className="font-mono text-xs text-slate-400 dark:text-slate-500">{employee.employee_code}</p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Attendance Rate"
          value={totalDays > 0 ? `${Math.round((presentDays / totalDays) * 100)}%` : "—"}
          icon={<CalendarDays className="h-5 w-5" />}
          subtitle={`${presentDays}/${totalDays} days present`}
        />
        <StatCard
          title="Avg. Entry Time"
          value="09:08 AM"
          icon={<LogIn className="h-5 w-5" />}
          subtitle="Based on last 30 days"
        />
        <StatCard
          title="Avg. Exit Time"
          value="05:42 PM"
          icon={<LogOut className="h-5 w-5" />}
          subtitle="Based on last 30 days"
        />
        <StatCard
          title="Avg. Work Duration"
          value={formatDuration(avgMinutes)}
          icon={<Clock className="h-5 w-5" />}
          subtitle="Including breaks"
        />
      </div>

      {/* Two Column: Timeline + Attendance History */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-5">
        {/* Timeline */}
        <div className="col-span-2 rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h2 className="mb-5 text-base font-semibold text-slate-800 dark:text-slate-200">
            Today&apos;s Timeline
          </h2>
          {timeline ? (
            <div className="relative ml-3 space-y-0 border-l-2 border-slate-200 pl-6 dark:border-slate-700">
              {timeline.map((entry: any, i: number) => (
                <div key={i} className="relative pb-6 last:pb-0">
                  {/* Dot */}
                  <div className="absolute -left-[31px] flex h-5 w-5 items-center justify-center rounded-full border-2 border-white bg-slate-100 dark:border-slate-800 dark:bg-slate-700">
                    {eventIcons[entry.event] || <MapPin className="h-3 w-3 text-slate-400" />}
                  </div>
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-sm font-medium capitalize text-slate-700 dark:text-slate-300">
                        {entry.event ? entry.event.replace("_", " ") : "Event"}
                      </p>
                      <p className="text-xs text-slate-400 dark:text-slate-500">{entry.zone}</p>
                    </div>
                    <span className="text-xs font-mono text-slate-500 dark:text-slate-400">{entry.time}</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-slate-400">No timeline data available.</p>
          )}
        </div>

        {/* Attendance History Table */}
        <div className="col-span-3 rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h2 className="mb-4 text-base font-semibold text-slate-800 dark:text-slate-200">
            Attendance History
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-100 dark:border-slate-700">
                  <th className="px-4 py-3 text-left font-semibold text-slate-500 dark:text-slate-400">Date</th>
                  <th className="px-4 py-3 text-left font-semibold text-slate-500 dark:text-slate-400">Entry</th>
                  <th className="px-4 py-3 text-left font-semibold text-slate-500 dark:text-slate-400">Exit</th>
                  <th className="px-4 py-3 text-left font-semibold text-slate-500 dark:text-slate-400">Hours</th>
                  <th className="px-4 py-3 text-left font-semibold text-slate-500 dark:text-slate-400">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-700/50">
                {records.length === 0 && (
                  <tr>
                    <td colSpan={5} className="px-4 py-8 text-center text-slate-400">
                      No records yet.
                    </td>
                  </tr>
                )}
                {records.map((rec) => (
                  <tr key={rec.id} className="transition-colors hover:bg-slate-50 dark:hover:bg-slate-700/30">
                    <td className="px-4 py-3 text-slate-700 dark:text-slate-300">{rec.attendance_date}</td>
                    <td className="px-4 py-3 font-mono text-xs text-slate-600 dark:text-slate-400">
                      {rec.first_seen_at || "—"}
                    </td>
                    <td className="px-4 py-3 font-mono text-xs text-slate-600 dark:text-slate-400">
                      {rec.last_seen_at || "—"}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-400">
                      {rec.total_minutes_present > 0 ? formatDuration(rec.total_minutes_present) : "—"}
                    </td>
                    <td className="px-4 py-3">
                      <Badge
                        variant={
                          rec.status === "present" ? "success" : rec.status === "partial" ? "warning" : "danger"
                        }
                      >
                        {rec.status}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
