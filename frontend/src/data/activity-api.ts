import type { ActivityPost, Photo } from './posts';

interface ApiActivity {
  id: number;
  title: string;
  publishedAt: string;
  summary: string | null;
  photos: Photo[];
}

const apiBaseUrl = (import.meta.env.PUBLIC_API_BASE_URL ?? '').replace(/\/+$/, '');

function toActivity(post: ApiActivity): ActivityPost {
  const photos = post.photos.map((photo) => ({
    src: photo.src.startsWith('/media/') ? `${apiBaseUrl}${photo.src}` : photo.src,
    alt: photo.alt,
  }));
  if (photos.length === 0) throw new Error('사진이 없는 활동 기록이 있습니다.');
  return {
    id: String(post.id),
    kind: 'activity',
    title: post.title,
    publishedAt: post.publishedAt,
    summary: post.summary ?? undefined,
    photos: photos as [Photo, ...Photo[]],
  };
}

export async function getPublicActivities(): Promise<ActivityPost[]> {
  const response = await fetch(`${apiBaseUrl}/api/activities`, { cache: 'no-store' });
  if (!response.ok) throw new Error(`활동 목록 조회 실패: ${response.status}`);
  const posts: ApiActivity[] = await response.json();
  return posts.map(toActivity);
}

export async function getPublicActivity(id: string): Promise<ActivityPost | null> {
  const response = await fetch(`${apiBaseUrl}/api/activities/${id}`, { cache: 'no-store' });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`활동 상세 조회 실패: ${response.status}`);
  const post: ApiActivity = await response.json();
  return toActivity(post);
}
