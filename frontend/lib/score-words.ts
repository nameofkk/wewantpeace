/**
 * 0~100 점수를 숫자로 보여 주지 않는다(2026-12-13 결정). 기존 화면은 숫자 자리에 이 단계 이름을 쓴다.
 *
 * - 사건 심각도(severity 0~100): /v2 와 같은 4단계(lib/v2/brief.ts 의 sevOf 와 같은 기준).
 *   한국어 이름은 정부 위기경보 4단계(관심·주의·경계·심각)를 따른다.
 *   제재·외교는 사람이 다치지 않는 일이라 언제나 1단계.
 * - 국가 긴장도(raw_score 0~100): 기존 5단계(안정·주의·경계·심각·극심) 이름을 그대로 쓴다.
 */
import { getTensionLevelLabel, type Lang } from "@/lib/i18n";

const SEVERITY_WORDS: Record<Lang, readonly string[]> = {
  ko: ["관심", "주의", "경계", "심각"],
  en: ["Watch", "Serious", "Severe", "Critical"],
};

const CALM_TOPICS = new Set(["sanctions", "diplomacy"]);

/** 1~4 */
export function severityLevel(severity: number, topic?: string | null): 1 | 2 | 3 | 4 {
  if (topic && CALM_TOPICS.has(topic)) return 1;
  if (severity >= 85) return 4;
  if (severity >= 65) return 3;
  if (severity >= 35) return 2;
  return 1;
}

export function severityWord(severity: number, lang: string, topic?: string | null): string {
  const words = SEVERITY_WORDS[lang === "ko" ? "ko" : "en"];
  return words[severityLevel(severity, topic) - 1];
}

/** 0~4, 서버의 tension_level 과 같은 경계(20·40·60·80) */
export function tensionLevelOf(score: number): 0 | 1 | 2 | 3 | 4 {
  if (score >= 80) return 4;
  if (score >= 60) return 3;
  if (score >= 40) return 2;
  if (score >= 20) return 1;
  return 0;
}

export function tensionWord(score: number, lang: string): string {
  return getTensionLevelLabel(tensionLevelOf(score), lang === "ko" ? "ko" : "en");
}
