"use client";

import { useI18n } from "@/lib/i18n/I18nProvider";
import { LANGS, type Lang } from "@/lib/i18n/dict";

const LABEL: Record<Lang, string> = { "zh-TW": "中文", en: "EN" };

export default function LangToggle() {
  const { lang, setLang } = useI18n();
  return (
    <div className="lang-toggle" role="group" aria-label="Language / 語言">
      {LANGS.map((l) => (
        <button
          key={l}
          className={l === lang ? "active" : ""}
          aria-pressed={l === lang}
          onClick={() => setLang(l)}
        >
          {LABEL[l]}
        </button>
      ))}
    </div>
  );
}
