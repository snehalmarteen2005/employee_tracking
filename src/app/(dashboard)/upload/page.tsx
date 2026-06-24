"use client";

import React, { useState, useCallback, useRef, useEffect } from "react";
import { UploadCloud, Video as VideoIcon, CheckCircle2, AlertCircle, Loader2, Eye, Users, Clock, Film } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { apiUpload, apiGet, apiPut, apiPost } from "@/lib/api-client";
import { cn } from "@/lib/utils";

export default function UploadPage() {
  const [isDragging, setIsDragging] = useState(false);
  const [videos, setVideos] = useState<any[]>([]);
  const [selectedVideo, setSelectedVideo] = useState<any>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [isUploading, setIsUploading] = useState(false);
  const [editingEmployeeId, setEditingEmployeeId] = useState<string | null>(null);
  const [editForm, setEditForm] = useState({ name: "", employee_code: "", department: "" });

  const fetchVideos = useCallback(async () => {
    try {
      const response = await apiGet<{ items: any[] }>("/videos/");
      setVideos(response.items);
    } catch (err) {
      console.error(err);
    }
  }, []);

  useEffect(() => {
    fetchVideos();
    // Poll for updates every 5 seconds
    const interval = setInterval(fetchVideos, 5000);
    return () => clearInterval(interval);
  }, [fetchVideos]);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") setIsDragging(true);
    else if (e.type === "dragleave") setIsDragging(false);
  }, []);

  const processUpload = async (file: File) => {
    try {
      setIsUploading(true);
      setUploadProgress(0);
      const response = await apiUpload<{ message: string }>("/videos/upload", file, (progress) => {
        setUploadProgress(progress);
      });
      alert(response.message);
      fetchVideos();
    } catch (err: any) {
      alert(err.message || "Upload failed");
    } finally {
      setIsUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      processUpload(files[0]);
    }
  }, []);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      processUpload(files[0]);
    }
  }, []);

  const viewVideoDetails = async (videoId: string) => {
    try {
      const data = await apiGet<any>(`/videos/${videoId}`);
      setSelectedVideo(data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleEditClick = (att: any) => {
    setEditingEmployeeId(att.employee_id);
    setEditForm({
      name: att.employee_name || "",
      employee_code: att.employee_code || "",
      department: att.department || "",
    });
  };

  const handleSaveIdentity = async (employeeId: string) => {
    try {
      await apiPut(`/videos/employees/${employeeId}/identify`, editForm);
      setEditingEmployeeId(null);
      if (selectedVideo) {
        viewVideoDetails(selectedVideo.id);
      }
    } catch (err: any) {
      alert(err.message || "Failed to update identity");
    }
  };

  const handleCancelProcessing = async (videoId: string) => {
    try {
      if (confirm("Are you sure you want to cancel processing for this video?")) {
        await apiPost<any>(`/videos/${videoId}/cancel`, {});
        fetchVideos();
      }
    } catch (err: any) {
      alert(err.message || "Failed to cancel processing");
    }
  };

  return (
    <div className="animate-fade-in space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Video Processing</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Upload surveillance footage for AI attendance analysis.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Upload Area */}
        <div className="col-span-1 lg:col-span-2">
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            className={cn(
              "flex h-80 w-full flex-col items-center justify-center rounded-2xl border-2 border-dashed transition-all",
              isDragging
                ? "border-indigo-500 bg-indigo-50 dark:border-indigo-400 dark:bg-indigo-900/20"
                : "border-slate-300 bg-slate-50 dark:border-slate-700 dark:bg-slate-800/30"
            )}
          >
            <div className="mb-4 flex h-20 w-20 items-center justify-center rounded-full bg-indigo-100 text-indigo-600 dark:bg-indigo-900/40 dark:text-indigo-400">
              <UploadCloud className="h-10 w-10" />
            </div>
            <h3 className="text-xl font-bold text-slate-800 dark:text-slate-200">
              Drag & Drop video here
            </h3>
            <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
              Supports MP4, AVI, MOV (Max 5GB)
            </p>
            <div className="mt-6 flex items-center gap-4">
              <div className="h-px w-16 bg-slate-200 dark:bg-slate-700" />
              <span className="text-sm font-medium text-slate-400 dark:text-slate-500">OR</span>
              <div className="h-px w-16 bg-slate-200 dark:bg-slate-700" />
            </div>
            <input
              type="file"
              ref={fileInputRef}
              className="hidden"
              accept=".mp4,.avi,.mov"
              onChange={handleFileSelect}
            />
            {isUploading ? (
              <div className="mt-6 flex w-64 flex-col items-center">
                <div className="flex w-full items-center justify-between text-xs font-semibold text-indigo-600">
                  <span>Uploading...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-700">
                  <div
                    className="h-full rounded-full bg-indigo-600 transition-all duration-300"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
              </div>
            ) : (
              <button
                onClick={() => fileInputRef.current?.click()}
                className="mt-6 rounded-xl bg-indigo-600 px-6 py-2.5 text-sm font-semibold text-white shadow-md shadow-indigo-500/20 transition-all hover:bg-indigo-700 hover:shadow-lg hover:shadow-indigo-500/30"
              >
                Browse Files
              </button>
            )}
          </div>
        </div>

        {/* Processing Queue */}
        <div className="col-span-1 flex flex-col rounded-2xl border border-slate-200/60 bg-white p-6 shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
          <h3 className="mb-4 font-semibold text-slate-800 dark:text-slate-200">Processing Queue</h3>
          <div className="flex-1 space-y-4 overflow-y-auto">
            {videos.filter(v => v.status === "processing" || v.status === "uploaded").map((vid) => (
              <div key={vid.id} className="rounded-xl border border-slate-100 p-4 dark:border-slate-700/50">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-2">
                    <VideoIcon className="h-4 w-4 text-slate-400" />
                    <p className="w-32 truncate text-sm font-medium text-slate-700 dark:text-slate-300" title={vid.filename}>
                      {vid.filename}
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Loader2 className="h-4 w-4 animate-spin text-blue-500" />
                    <button
                      onClick={() => handleCancelProcessing(vid.id)}
                      className="text-xs font-semibold text-rose-500 hover:text-rose-700 transition-colors"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
                <div className="mt-3">
                  <div className="flex items-center justify-between text-xs">
                    <span className="capitalize text-slate-500 dark:text-slate-400">{vid.current_stage || "queued"}</span>
                    <span className="font-medium text-slate-700 dark:text-slate-300">{vid.progress?.percentage || 0}%</span>
                  </div>
                  <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-700">
                    <div
                      className="h-full rounded-full bg-indigo-600 transition-all"
                      style={{ width: `${vid.progress?.percentage || 0}%` }}
                    />
                  </div>
                </div>
              </div>
            ))}
            {videos.filter(v => v.status === "processing" || v.status === "uploaded").length === 0 && (
              <p className="text-center text-sm text-slate-500">No active jobs.</p>
            )}
          </div>
        </div>
      </div>

      {/* Video History Table */}
      <div className="rounded-2xl border border-slate-200/60 bg-white shadow-sm dark:border-slate-700/60 dark:bg-slate-800/80">
        <div className="border-b border-slate-100 p-6 dark:border-slate-700/50">
          <h3 className="font-semibold text-slate-800 dark:text-slate-200">Upload History</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-slate-50/80 dark:bg-slate-800/50">
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Filename</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Uploaded At</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Duration</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Persons Found</th>
                <th className="px-6 py-3.5 text-left font-semibold text-slate-500 dark:text-slate-400">Status</th>
                <th className="px-6 py-3.5 text-right font-semibold text-slate-500 dark:text-slate-400">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-700/50">
              {videos.map((vid) => (
                <tr key={vid.id} className="transition-colors hover:bg-slate-50/80 dark:hover:bg-slate-700/30">
                  <td className="whitespace-nowrap px-6 py-4 font-medium text-slate-800 dark:text-slate-200">
                    {vid.filename}
                  </td>
                  <td className="whitespace-nowrap px-6 py-4 text-slate-600 dark:text-slate-400">
                    {vid.uploaded_at ? new Date(vid.uploaded_at).toLocaleString() : "—"}
                  </td>
                  <td className="whitespace-nowrap px-6 py-4 text-slate-600 dark:text-slate-400">
                    {vid.duration_seconds
                      ? `${Math.floor(vid.duration_seconds / 60)}m ${Math.round(vid.duration_seconds % 60)}s`
                      : "—"}
                  </td>
                  <td className="whitespace-nowrap px-6 py-4">
                    <span className="inline-flex items-center gap-1 text-slate-700 dark:text-slate-300">
                      <Users className="h-3.5 w-3.5" />
                      {vid.persons_detected || 0}
                    </span>
                  </td>
                  <td className="whitespace-nowrap px-6 py-4">
                    <Badge variant={vid.status === "completed" ? "success" : vid.status === "failed" ? "danger" : "info"}>
                      {vid.status}
                    </Badge>
                  </td>
                  <td className="whitespace-nowrap px-6 py-4 text-right">
                    {vid.status === "completed" && (
                      <button
                        onClick={() => viewVideoDetails(vid.id)}
                        className="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium text-indigo-600 transition-colors hover:bg-indigo-50 dark:text-indigo-400 dark:hover:bg-indigo-900/30"
                      >
                        <Eye className="h-3.5 w-3.5" /> View Details
                      </button>
                    )}
                    {(vid.status === "processing" || vid.status === "uploaded") && (
                      <button
                        onClick={() => handleCancelProcessing(vid.id)}
                        className="inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium text-rose-600 transition-colors hover:bg-rose-50 dark:text-rose-400 dark:hover:bg-rose-900/30"
                      >
                        Cancel
                      </button>
                    )}
                  </td>
                </tr>
              ))}
              {videos.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-sm text-slate-400">
                    No videos uploaded yet. Upload a video to start processing.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Video Details Modal */}
      {selectedVideo && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4" onClick={() => setSelectedVideo(null)}>
          <div
            className="max-h-[80vh] w-full max-w-3xl overflow-y-auto rounded-2xl bg-white p-8 shadow-2xl dark:bg-slate-800"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                <Film className="inline-block h-5 w-5 mr-2 text-indigo-500" />
                {selectedVideo.filename}
              </h2>
              <button onClick={() => setSelectedVideo(null)} className="text-slate-400 hover:text-slate-600 text-2xl">&times;</button>
            </div>

            {/* Video Stats */}
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-4 mb-6">
              <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-700/50">
                <p className="text-xs text-slate-500">Status</p>
                <p className="mt-1 font-semibold text-slate-800 dark:text-slate-200 capitalize">{selectedVideo.status}</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-700/50">
                <p className="text-xs text-slate-500">Duration</p>
                <p className="mt-1 font-semibold text-slate-800 dark:text-slate-200">
                  {selectedVideo.duration_seconds ? `${Math.floor(selectedVideo.duration_seconds / 60)}m ${Math.round(selectedVideo.duration_seconds % 60)}s` : "—"}
                </p>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-700/50">
                <p className="text-xs text-slate-500">People Detected</p>
                <p className="mt-1 font-semibold text-slate-800 dark:text-slate-200">{selectedVideo.attendance?.length || 0}</p>
              </div>
              <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-700/50">
                <p className="text-xs text-slate-500">Tracking Events</p>
                <p className="mt-1 font-semibold text-slate-800 dark:text-slate-200">{selectedVideo.tracking_events || 0}</p>
              </div>
            </div>

            {/* Zone Heatmap */}
            {selectedVideo.zone_heatmap && selectedVideo.zone_heatmap.length > 0 && (
              <div className="mb-6">
                <h3 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-300">Zone Heatmap</h3>
                <div className="flex flex-wrap gap-2">
                  {selectedVideo.zone_heatmap.map((z: any, i: number) => (
                    <div key={i} className="rounded-lg bg-indigo-50 px-3 py-2 text-xs dark:bg-indigo-900/30">
                      <span className="font-semibold text-indigo-700 dark:text-indigo-300">{z.zone}</span>
                      <span className="ml-2 text-indigo-500">{z.count} events</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Detected Employees Table */}
            {selectedVideo.attendance && selectedVideo.attendance.length > 0 && (
              <div>
                <h3 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-300">Detected Employees</h3>
                <div className="overflow-x-auto rounded-xl border border-slate-200 dark:border-slate-700">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="bg-slate-50 dark:bg-slate-700/50">
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Face</th>
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Employee</th>
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Code</th>
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Department</th>
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Entry</th>
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Exit</th>
                        <th className="px-4 py-2.5 text-left font-semibold text-slate-500">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 dark:divide-slate-700/50">
                      {selectedVideo.attendance.map((att: any) => (
                        <tr key={att.id} className="hover:bg-slate-50/80 dark:hover:bg-slate-700/30">
                          <td className="px-4 py-3">
                            <div className="h-10 w-10 overflow-hidden rounded-full border border-slate-200 dark:border-slate-600 bg-slate-100">
                              {att.face_image_url ? (
                                <img src={`http://localhost:8000${att.face_image_url}`} alt={att.employee_name} className="h-full w-full object-cover" />
                              ) : (
                                <Users className="h-full w-full p-2 text-slate-400" />
                              )}
                            </div>
                          </td>
                          {editingEmployeeId === att.employee_id ? (
                            <>
                              <td className="px-4 py-3"><input type="text" placeholder="Real Name" value={editForm.name} onChange={e => setEditForm({...editForm, name: e.target.value})} className="w-full rounded border px-2 py-1 dark:bg-slate-800" /></td>
                              <td className="px-4 py-3"><input type="text" placeholder="EMP-XXX" value={editForm.employee_code} onChange={e => setEditForm({...editForm, employee_code: e.target.value})} className="w-24 rounded border px-2 py-1 dark:bg-slate-800" /></td>
                              <td className="px-4 py-3"><input type="text" placeholder="Dept" value={editForm.department} onChange={e => setEditForm({...editForm, department: e.target.value})} className="w-24 rounded border px-2 py-1 dark:bg-slate-800" /></td>
                            </>
                          ) : (
                            <>
                              <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-200">{att.employee_name}</td>
                              <td className="px-4 py-3 font-mono text-xs text-slate-500">{att.employee_code}</td>
                              <td className="px-4 py-3 text-slate-500">{att.department}</td>
                            </>
                          )}
                          <td className="px-4 py-3 font-mono text-xs text-slate-500">{att.first_seen_at || "—"}</td>
                          <td className="px-4 py-3 font-mono text-xs text-slate-500">{att.last_seen_at || "—"}</td>
                          <td className="px-4 py-3">
                            {editingEmployeeId === att.employee_id ? (
                              <div className="flex gap-2">
                                <button onClick={() => handleSaveIdentity(att.employee_id)} className="rounded bg-indigo-600 px-2 py-1 text-xs text-white hover:bg-indigo-700">Save</button>
                                <button onClick={() => setEditingEmployeeId(null)} className="rounded bg-slate-200 px-2 py-1 text-xs text-slate-700 hover:bg-slate-300 dark:bg-slate-700 dark:text-slate-300">Cancel</button>
                              </div>
                            ) : att.is_unknown ? (
                              <button onClick={() => handleEditClick(att)} className="rounded border border-indigo-200 bg-indigo-50 px-2 py-1 text-xs font-medium text-indigo-600 hover:bg-indigo-100 dark:border-indigo-900/50 dark:bg-indigo-900/20 dark:text-indigo-400">Identify</button>
                            ) : (
                              <button onClick={() => handleEditClick(att)} className="rounded border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-700/50 dark:bg-slate-700 dark:text-slate-300">Modify</button>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
