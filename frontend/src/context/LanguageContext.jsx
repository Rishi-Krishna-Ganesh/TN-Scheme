import React, { createContext, useContext, useState } from 'react';
import { translations } from '../i18n/translations';

const LanguageContext = createContext(null);

export function LanguageProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('tn_scheme_lang') || 'en');

  const toggleLanguage = (nextLang) => {
    const resolved = nextLang || (lang === 'en' ? 'ta' : 'en');
    setLang(resolved);
    localStorage.setItem('tn_scheme_lang', resolved);
  };

  const t = (key) => translations[lang]?.[key] || translations.en[key] || key;

  return (
    <LanguageContext.Provider value={{ lang, setLang: toggleLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  return useContext(LanguageContext);
}
