/**
 * 외부 사진 이용 규칙 (worker/media_policy.py 와 같은 기준).
 *
 * 언론사 피드에 실려 온 사진은 우리 화면·공유 이미지에 써도 된다는 허락이 확인되지 않았다.
 * 이용 허락이 확인된 사이트만 NEXT_PUBLIC_MEDIA_ALLOWED_HOSTS 에 쉼표로 적는다 (하위 도메인 포함).
 * 비워 두면 외부 사진을 쓰지 않고, 화면은 사진 없는 모양으로 나온다.
 */
const allowedHosts: string[] = (process.env.NEXT_PUBLIC_MEDIA_ALLOWED_HOSTS || "")
  .split(",")
  .map((h) => h.trim().toLowerCase().replace(/^\.+/, ""))
  .filter(Boolean);

export function photoAllowed(url: string | null | undefined): boolean {
  if (!url || !/^https?:\/\//i.test(url)) return false;
  let host = "";
  try {
    host = new URL(url).hostname.toLowerCase();
  } catch {
    return false;
  }
  return allowedHosts.some((h) => host === h || host.endsWith(`.${h}`));
}
