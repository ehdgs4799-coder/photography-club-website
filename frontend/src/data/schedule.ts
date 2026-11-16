export interface ScheduleEvent {
  id: number;
  date: string; // YYYY-MM-DD
  title: string;
}

export function getSeoulYearMonth(date = new Date()): { year: number; monthIndex: number } {
  const parts = new Intl.DateTimeFormat('en-US', {
    timeZone: 'Asia/Seoul', year: 'numeric', month: 'numeric',
  }).formatToParts(date);
  return {
    year: Number(parts.find((part) => part.type === 'year')?.value),
    monthIndex: Number(parts.find((part) => part.type === 'month')?.value) - 1,
  };
}

export interface CalendarDay {
  iso: string;
  day: number;
  inMonth: boolean;
}

export function getCalendarDays(year: number, monthIndex: number): CalendarDay[] {
  const firstWeekday = new Date(Date.UTC(year, monthIndex, 1)).getUTCDay();
  const daysInMonth = new Date(Date.UTC(year, monthIndex + 1, 0)).getUTCDate();
  const cellCount = Math.max(35, Math.ceil((firstWeekday + daysInMonth) / 7) * 7);

  return Array.from({ length: cellCount }, (_, index) => {
    const date = new Date(Date.UTC(year, monthIndex, index - firstWeekday + 1));
    return {
      iso: date.toISOString().slice(0, 10),
      day: date.getUTCDate(),
      inMonth: date.getUTCFullYear() === year && date.getUTCMonth() === monthIndex,
    };
  });
}
