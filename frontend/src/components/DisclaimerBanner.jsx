import React from 'react';
import { ShieldAlert } from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function DisclaimerBanner() {
  const { t } = useLanguage();
  return (
    <div className="bg-amber-50 border-b border-amber-200 text-amber-950 text-xs sm:text-sm py-2 px-4 no-print">
      <div className="max-w-7xl mx-auto flex items-start sm:items-center gap-2">
        <ShieldAlert className="w-4 h-4 text-amber-700 shrink-0 mt-0.5 sm:mt-0" />
        <p className="font-medium leading-snug">{t('disclaimer')}</p>
      </div>
    </div>
  );
}
