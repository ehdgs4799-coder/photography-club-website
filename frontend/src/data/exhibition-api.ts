import type { ExhibitionArtist, ExhibitionPost, Photo } from './posts';

interface ApiPhoto {
  src: string;
  alt: string;
}

interface ApiArtist {
  cohort: string;
  artist: string;
  title: string;
  photos: ApiPhoto[];
}

interface ApiExhibition {
  id: number;
  title: string;
  publishedAt: string;
  summary: string | null;
  period: string | null;
  venue: string | null;
  artists: ApiArtist[];
}

const apiBaseUrl = (import.meta.env.PUBLIC_API_BASE_URL ?? '').replace(/\/+$/, '');

function photoSource(src: string): string {
  return src.startsWith('/media/') ? `${apiBaseUrl}${src}` : src;
}

function toExhibition(post: ApiExhibition): ExhibitionPost {
  const artists = post.artists.map((artist): ExhibitionArtist => {
    const photos = artist.photos.map((photo): Photo => ({ src: photoSource(photo.src), alt: photo.alt }));
    if (photos.length === 0) throw new Error('사진이 없는 전시 작가가 있습니다.');
    return { cohort: artist.cohort, artist: artist.artist, title: artist.title, photos: photos as [Photo, ...Photo[]] };
  });
  if (artists.length === 0) throw new Error('작가가 없는 전시가 있습니다.');
  return {
    id: String(post.id),
    kind: 'exhibition',
    title: post.title,
    publishedAt: post.publishedAt,
    summary: post.summary ?? undefined,
    period: post.period ?? undefined,
    venue: post.venue ?? undefined,
    artists: artists as [ExhibitionArtist, ...ExhibitionArtist[]],
  };
}

export async function getPublicExhibitions(): Promise<ExhibitionPost[]> {
  const response = await fetch(`${apiBaseUrl}/api/exhibitions`, { cache: 'no-store' });
  if (!response.ok) throw new Error(`전시 목록 조회 실패: ${response.status}`);
  const posts: ApiExhibition[] = await response.json();
  return posts.map(toExhibition);
}

export async function getPublicExhibition(id: string): Promise<ExhibitionPost | null> {
  const response = await fetch(`${apiBaseUrl}/api/exhibitions/${id}`, { cache: 'no-store' });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`전시 상세 조회 실패: ${response.status}`);
  const post: ApiExhibition = await response.json();
  return toExhibition(post);
}
