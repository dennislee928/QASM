"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { dicts, type Key, type Lang } from "./dict";

const STORAGE_KEY = "pqc-lang";

type Vars = Record<string, string | number>;

interface I18nCtx {
  lang: Lang;
  setLang: (l: Lang) => void;
  t: (key: Key, vars?: Vars) => string;
  /** Pick from inline bilingual data, e.g. quiz questions. */
  pick: <T>(v: { zh: T; en: T }) => T;
}

const Ctx = createContext<I18nCtx | null>(null);

export function format(s: string, vars?: Vars): string {
  if (!vars) return s;
  return s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
}

export function I18nProvider({ children }: { children: React.ReactNode }) {
  // Start with zh-TW so the server HTML and the first client render match,
  // then switch to the stored or browser language after mount.
  const [lang, setLangState] = useState<Lang>("zh-TW");

  useEffect(() => {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    if (stored === "en" || stored === "zh-TW") {
      setLangState(stored);
    } else if (!navigator.language.toLowerCase().startsWith("zh")) {
      setLangState("en");
    }
  }, []);

  useEffect(() => {
    document.documentElement.lang = lang;
    document.title = dicts[lang]["meta.title"];
  }, [lang]);

  const setLang = useCallback((l: Lang) => {
    setLangState(l);
    window.localStorage.setItem(STORAGE_KEY, l);
  }, []);

  const t = useCallback((key: Key, vars?: Vars) => format(dicts[lang][key], vars), [lang]);
  const pick = useCallback(<T,>(v: { zh: T; en: T }) => (lang === "en" ? v.en : v.zh), [lang]);

  return <Ctx.Provider value={{ lang, setLang, t, pick }}>{children}</Ctx.Provider>;
}

export function useI18n(): I18nCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("useI18n must be used inside <I18nProvider>");
  return c;
}
