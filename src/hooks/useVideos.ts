import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { VideoService } from "@/services/video.service";

export function useVideos() {
  return useQuery({
    queryKey: ["videos"],
    queryFn: () => VideoService.getVideos(),
  });
}

export function useActiveJobs() {
  return useQuery({
    queryKey: ["videos", "jobs"],
    queryFn: () => VideoService.getActiveJobs(),
    refetchInterval: 3000, // Poll every 3 seconds
  });
}

export function useUploadVideo() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (file: File) => VideoService.uploadVideo(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["videos"] });
      queryClient.invalidateQueries({ queryKey: ["videos", "jobs"] });
    },
  });
}
