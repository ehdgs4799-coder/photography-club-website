export interface Officer {
  number: string;
  name: string;
  role: string;
  term: string;
  introduction: string;
}

// 화면 확인용 20명 자리입니다. 실제 운영진 명단이 준비되면 교체하세요.
export const officers: Officer[] = Array.from({ length: 20 }, (_, index) => {
  const number = String(index + 1).padStart(2, '0');
  return {
    number,
    name: `운영진 ${number}`,
    role: '역할 준비 중',
    term: '기수 준비 중',
    introduction: '소개 내용을 준비하고 있습니다.',
  };
});
