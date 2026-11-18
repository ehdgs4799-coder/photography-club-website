export interface AboutActivity {
  id: number;
  position: number;
  title: string;
  description: string;
}

export interface Officer {
  id: number;
  position: number;
  name: string;
  role: string;
  term: string;
  introduction: string;
  photoSrc: string | null;
}

const apiBaseUrl = (import.meta.env.PUBLIC_API_BASE_URL ?? '').replace(/\/+$/, '');

export function aboutPhotoUrl(src: string | null): string | null {
  return src?.startsWith('/media/') ? `${apiBaseUrl}${src}` : src;
}

async function getPublicList<T>(path: string): Promise<T[]> {
  const response = await fetch(`${apiBaseUrl}${path}`, { cache: 'no-store' });
  if (!response.ok) throw new Error(`소개 정보 조회 실패: ${response.status}`);
  const items: unknown = await response.json();
  if (!Array.isArray(items)) throw new Error('잘못된 소개 정보 응답');
  return items as T[];
}

export const getAboutActivities = () => getPublicList<AboutActivity>('/api/about/activities');
export const getOfficers = () => getPublicList<Officer>('/api/about/officers');
