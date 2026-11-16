export interface Photo {
  src: string;
  alt: string;
}

export interface ExhibitionArtist {
  cohort: string;
  artist: string;
  title: string;
  photos: [Photo, ...Photo[]];
}

interface PostBase {
  id: string;
  title: string;
  publishedAt: string; // ISO 날짜/시간
  summary?: string;
}

export interface ActivityPost extends PostBase {
  kind: 'activity';
  photos: [Photo, ...Photo[]];
}

export interface ExhibitionPost extends PostBase {
  kind: 'exhibition';
  artists: [ExhibitionArtist, ...ExhibitionArtist[]];
  period?: string;
  venue?: string;
}

export type Post = ActivityPost | ExhibitionPost;

// 화면 확인용 샘플입니다. 실제 동아리 기록이 준비되면 사진과 내용을 교체하세요.
export const activityPosts: ActivityPost[] = [
  {
    id: '3',
    kind: 'activity',
    title: '샘플 · 부산의 풍경',
    publishedAt: '2026-11-03T12:00:00+09:00',
    photos: [
      { src: '/gallery/sample-busan-beach.jpg', alt: '부산 해운대 해변의 풍경' },
      { src: '/gallery/sample-photographer.jpg', alt: '카메라로 사진을 찍는 사람' },
      { src: '/gallery/sample-street-day.jpg', alt: '햇빛이 드는 거리의 사람들' },
    ],
    summary: '화면 확인을 위한 샘플 사진입니다. 동아리 활동 기록이 아닙니다.',
  },
  {
    id: '1',
    kind: 'activity',
    title: '샘플 · 낮의 풍경',
    publishedAt: '2026-11-01T12:00:00+09:00',
    photos: [
      { src: '/gallery/sample-street-day.jpg', alt: '햇빛이 드는 거리의 사람들' },
      { src: '/gallery/sample-busan-beach.jpg', alt: '부산 해운대 해변의 풍경' },
      { src: '/gallery/sample-photographer.jpg', alt: '카메라로 사진을 찍는 사람' },
      { src: '/gallery/sample-street-night.jpg', alt: '네온사인이 켜진 밤거리' },
    ],
    summary: '갤러리 화면 확인을 위한 샘플 사진입니다. 동아리 활동 기록이 아닙니다.',
  },
  {
    id: '2',
    kind: 'activity',
    title: '샘플 · 밤의 거리',
    publishedAt: '2026-10-01T12:00:00+09:00',
    photos: [
      { src: '/gallery/sample-street-night.jpg', alt: '네온사인이 켜진 밤거리' },
      { src: '/gallery/sample-photographer.jpg', alt: '카메라로 사진을 찍는 사람' },
      { src: '/gallery/sample-busan-beach.jpg', alt: '부산 해운대 해변의 풍경' },
      { src: '/gallery/sample-street-day.jpg', alt: '햇빛이 드는 거리의 사람들' },
    ],
    summary: '여러 사진을 보여주는 상세 페이지의 샘플입니다. 동아리 활동 기록이 아닙니다.',
  },
];

export const exhibitionPosts: ExhibitionPost[] = [
  {
    id: '3',
    kind: 'exhibition',
    title: '샘플 · 도시의 순간',
    publishedAt: '2026-10-03T12:00:00+09:00',
    artists: [
      { cohort: '외부 사진가', artist: 'Ryoji Iwata', title: '도쿄 거리 사진 · 화면 예시', photos: [
        { src: '/gallery/sample-ryoji-tokyo-night.jpg', alt: '눈 내리는 도쿄 밤거리의 보행자들' },
        { src: '/gallery/sample-ryoji-street-light.jpg', alt: '밤거리의 빛 아래 걷는 사람' },
        { src: '/gallery/sample-ryoji-crossing.jpg', alt: '도쿄 교차로를 건너는 사람들을 내려다본 모습' },
      ] },
      { cohort: '외부 사진가', artist: 'Josh Hild', title: '시애틀 거리 사진 · 화면 예시', photos: [
        { src: '/gallery/sample-josh-day-street.jpg', alt: '시애틀 거리에서 건물 옆을 걷는 사람들' },
        { src: '/gallery/sample-josh-neon-street.jpg', alt: '도심의 높은 건물 사이 밤거리를 걷는 사람들' },
        { src: '/gallery/sample-josh-rainy-street.jpg', alt: '비가 내린 시애틀의 불빛이 있는 밤거리' },
      ] },
    ],
    period: '화면 구성 예시 · 실제 전시 아님',
    summary: '공개 사진으로 구성한 화면 확인용 샘플입니다. 입자 동아리의 전시나 회원 작품이 아닙니다.',
  },
  {
    id: '1',
    kind: 'exhibition',
    title: '샘플 · 사진 전시 공간',
    publishedAt: '2026-09-01T12:00:00+09:00',
    artists: [
      { cohort: '25기', artist: '샘플 작가 01', title: '샘플 작품 01', photos: [
        { src: '/gallery/sample-photo-exhibition.jpg', alt: '사진 작품이 걸린 전시 공간' },
        { src: '/gallery/sample-gallery-visitors.jpg', alt: '전시 공간을 관람하는 사람들' },
      ] },
      { cohort: '25기', artist: '샘플 작가 02', title: '샘플 작품 02', photos: [
        { src: '/gallery/sample-gallery-abstract.jpg', alt: '현대 미술 전시를 관람하는 사람들' },
        { src: '/gallery/sample-gallery-orange.jpg', alt: '주황색 벽이 있는 전시 공간' },
      ] },
    ],
    period: '샘플 이미지 · 실제 전시 아님',
    summary: '전시회 화면 확인을 위한 샘플 사진입니다. 입자 전시 기록이 아닙니다.',
  },
  {
    id: '2',
    kind: 'exhibition',
    title: '샘플 · 전시 관람',
    publishedAt: '2026-08-01T12:00:00+09:00',
    artists: [
      { cohort: '25기', artist: '샘플 작가 01', title: '샘플 작품 01', photos: [
        { src: '/gallery/sample-gallery-visitors.jpg', alt: '전시 공간을 관람하는 사람들' },
        { src: '/gallery/sample-photo-exhibition.jpg', alt: '사진 작품이 걸린 전시 공간' },
      ] },
      { cohort: '25기', artist: '샘플 작가 02', title: '샘플 작품 02', photos: [
        { src: '/gallery/sample-gallery-viewers.jpg', alt: '미술 작품 앞에 선 두 관람객' },
        { src: '/gallery/sample-art-fair.jpg', alt: '조각과 회화 작품이 전시된 공간' },
      ] },
    ],
    period: '샘플 이미지 · 실제 전시 아님',
    summary: '여러 사진을 보여주는 상세 페이지의 샘플입니다. 입자 전시 기록이 아닙니다.',
  },
];

export function newestPosts<T extends { publishedAt: string }>(posts: readonly T[], limit?: number): T[] {
  const sorted = [...posts].sort((a, b) => Date.parse(b.publishedAt) - Date.parse(a.publishedAt));
  return limit === undefined ? sorted : sorted.slice(0, limit);
}

export const recentPosts = newestPosts<Post>([...activityPosts, ...exhibitionPosts], 6);
export const latestExhibition = newestPosts(exhibitionPosts, 1)[0];

export function postCover(post: Post): Photo {
  return post.kind === 'activity' ? post.photos[0] : post.artists[0].photos[0];
}

export function postPhotoCount(post: Post): number {
  return post.kind === 'activity' ? post.photos.length : post.artists.reduce((count, artist) => count + artist.photos.length, 0);
}

export function postUrl(post: Post): string {
  return post.kind === 'activity' ? `/activities/${post.id}/` : `/exhibitions/${post.id}/`;
}

export function postDate(date: string): string {
  return new Intl.DateTimeFormat('ko-KR', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(date));
}
