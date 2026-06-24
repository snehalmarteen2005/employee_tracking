"use client";

import React, { useState, useMemo, useEffect } from "react";
import Link from "next/link";
import { Eye, MoreHorizontal, Folder, ArrowLeft, Video, Calendar, Users } from "lucide-react";
import { SearchInput } from "@/components/ui/SearchInput";
import { Badge } from "@/components/ui/Badge";
import { useEmployees } from "@/hooks/useEmployees";
import { getInitials, cn } from "@/lib/utils";
import { apiGet } from "@/lib/api-client";

export default function EmployeesPage() {
  const [search, setSearch] = useState("");
  const [selectedVideoId, setSelectedVideoId] = useState<string | null>(null);
  const [videos, setVideos] = useState<any[]>([]);

  useEffect(() => {
    const fetchVideos = async () => {
      try {
        const res = await apiGet<any>('/videos/');
        if (res && res.items) {
          setVideos(res.items.filter((v: any) => v.status === 'completed'));
        }
      } catch (e) {
        console.error(e);
      }
    };
    fetchVideos();
  }, []);

  const { data: employees = [], isLoading } = useEmployees(selectedVideoId === "all" ? undefined : (selectedVideoId || undefined));

  const filtered = useMemo(() => {
    if (!search) return employees;
    const q = search.toLowerCase();
    return employees.filter(
      (e) =>
        e.name.toLowerCase().includes(q) ||
        e.employee_code.toLowerCase().includes(q) ||
        (e.department && e.department.toLowerCase().includes(q))
    );
  }, [search, employees]);

  if (!selectedVideoId) {
    return (
      <div className="animate-fade-in space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Employee Sessions</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Select a video to view the employees detected in that session, or view the global directory.
          </p>
        </div>
        
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
          <div 
            onClick={() => setSelectedVideoId("all")}
            className="cursor-pointer group flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition-all hover:border-indigo-500 hover:shadow-md dark:border-slate-700 dark:bg-slate-800"
          >
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600 dark:bg-indigo-900/30 dark:text-indigo-400">
              <Users className="h-6 w-6" />
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400">All Employees</h3>
              <p className="text-xs text-slate-500">Global Directory</p>
            </div>
          </div>
          
          {videos.map((v) => (
            <div 
              key={v.id}
              onClick={() => setSelectedVideoId(v.id)}
              className="cursor-pointer group flex flex-col gap-3 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition-all hover:border-indigo-500 hover:shadow-md dark:border-slate-700 dark:bg-slate-800"
            >
              <div className="flex items-center justify-between">
                <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-slate-100 text-slate-600 group-hover:bg-indigo-50 group-hover:text-indigo-600 dark:bg-slate-700 dark:text-slate-300 dark:group-hover:bg-indigo-900/30 dark:group-hover:text-indigo-400">
                  <Folder className="h-6 w-6" />
                </div>
                <Badge variant="success">Processed</Badge>
              </div>
              <div>
                <h3 className="font-semibold truncate text-slate-900 dark:text-white group-hover:text-indigo-600 dark:group-hover:text-indigo-400" title={v.filename}>{v.filename}</h3>
                <div className="mt-1 flex items-center gap-2 text-xs text-slate-500">
                  <Calendar className="h-3.5 w-3.5" />
                  {new Date(v.uploaded_at).toLocaleDateString()}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  const selectedVideoName = selectedVideoId === "all" ? "All Employees" : videos.find(v => v.id === selectedVideoId)?.filename || "Video Session";

  return (
    <div className="animate-fade-in space-y-6">
      {/* Back Button */}
      <button
        onClick={() => setSelectedVideoId(null)}
        className="inline-flex items-center gap-1.5 text-sm font-medium text-slate-500 transition-colors hover:text-indigo-600 dark:text-slate-400 dark:hover:text-indigo-400"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Folders
      </button>

      {/* Page Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{selectedVideoName}</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            {isLoading ? "Loading..." : `${employees.length} employees detected.`}
          </p>
        </div>
        <SearchInput
          value={search}
          onChange={setSearch}
          placeholder="Search by name, code, dept..."
          className="w-full sm:w-72"
        />
      </div>

      {/* Table */}
      <div className="overflow-hidden rounded-2xl border border-slate-200/60 bg-white shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-slate-100 bg-slate-50/80 dark:border-slate-700 dark:bg-slate-800/50">
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Employee</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Code</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Department</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Attendance</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Status</th>
                <th className="px-6 py-3.5 text-right font-semibold text-slate-500 dark:text-slate-400">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-700/50">
              {filtered.map((emp) => {
                const pct = emp.attendance_summary
                  ? Math.round((emp.attendance_summary.present_days / emp.attendance_summary.total_days) * 100)
                  : 0;

                return (
                  <tr
                    key={emp.id}
                    className="transition-colors hover:bg-slate-50/80 dark:hover:bg-slate-700/30"
                  >
                    {/* Avatar + Name */}
                    <td className="whitespace-nowrap px-6 py-4">
                      <div className="flex items-center gap-3">
                        {emp.profile_image_path ? (
                           <img src={`http://localhost:8000${emp.profile_image_path}`} alt={emp.name} className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full object-cover shadow-sm" />
                        ) : (
                          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-indigo-500 to-violet-600 text-xs font-bold text-white shadow-sm">
                            {getInitials(emp.name || "?")}
                          </div>
                        )}
                        <div>
                          <p className="font-medium text-slate-800 dark:text-slate-200">{emp.name}</p>
                          <p className="text-xs text-slate-400 dark:text-slate-500">{emp.designation}</p>
                        </div>
                      </div>
                    </td>
                    <td className="whitespace-nowrap px-6 py-4 font-mono text-xs text-slate-600 dark:text-slate-400">
                      {emp.employee_code}
                    </td>
                    <td className="whitespace-nowrap px-6 py-4 text-slate-600 dark:text-slate-400">
                      {emp.department}
                    </td>
                    {/* Attendance Bar */}
                    <td className="whitespace-nowrap px-6 py-4">
                      <div className="flex items-center gap-2">
                        <div className="h-2 w-20 overflow-hidden rounded-full bg-slate-100 dark:bg-slate-700">
                          <div
                            className={cn(
                              "h-full rounded-full transition-all",
                              pct >= 90 ? "bg-emerald-500" : pct >= 75 ? "bg-amber-500" : "bg-red-500"
                            )}
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                        <span className="text-xs font-medium text-slate-600 dark:text-slate-400">{pct}%</span>
                      </div>
                    </td>
                    <td className="whitespace-nowrap px-6 py-4">
                      <Badge variant={emp.is_active ? "success" : "danger"}>
                        {emp.is_active ? "Active" : "Inactive"}
                      </Badge>
                    </td>
                    <td className="whitespace-nowrap px-6 py-4 text-right">
                      <Link
                        href={`/employees/${emp.id}`}
                        className="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium text-indigo-600 transition-colors hover:bg-indigo-50 dark:text-indigo-400 dark:hover:bg-indigo-900/30"
                      >
                        <Eye className="h-3.5 w-3.5" /> View
                      </Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
