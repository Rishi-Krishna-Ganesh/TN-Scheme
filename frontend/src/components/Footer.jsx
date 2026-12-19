import React from 'react';
import { ExternalLink, Shield } from 'lucide-react';

const SOURCES = [
  { label: 'tn.gov.in/schemes', url: 'https://www.tn.gov.in/schemes.php' },
  { label: 'myscheme.gov.in', url: 'https://www.myscheme.gov.in/' },
  { label: 'tnagrisnet.tn.gov.in', url: 'https://www.tnagrisnet.tn.gov.in/home/schemes/' },
  { label: 'tahdco.com', url: 'https://tahdco.com/' },
  { label: 'tnsocialwelfare.tn.gov.in', url: 'https://tnsocialwelfare.tn.gov.in/' },
  { label: 'tnadw.tn.gov.in', url: 'https://tnadw.tn.gov.in/' },
  { label: 'data.gov.in', url: 'https://data.gov.in/' },
  { label: 'stationeryprinting.tn.gov.in', url: 'https://www.stationeryprinting.tn.gov.in/' },
];

export default function Footer() {
  return (
    <footer className="bg-gov-navy text-blue-100 mt-12 border-t border-blue-900 no-print">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <h3 className="text-white font-bold text-base mb-2">
              AI-Based Tamil Nadu Rural Government Scheme Recommender
            </h3>
            <p className="text-xs text-blue-200 leading-relaxed">
              Academic & Digital Governance Engineering Prototype covering all 38 districts of Tamil Nadu.
              Built with Explainable AI, Mandatory Statutory Rule Gates, and Human-in-the-Loop Verification.
            </p>
          </div>
          <div>
            <h4 className="text-white font-semibold text-sm mb-2">Authentic Reference Sources</h4>
            <div className="flex flex-wrap gap-2">
              {SOURCES.map((s) => (
                <a
                  key={s.label}
                  href={s.url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-xs bg-gov-blue hover:bg-gov-primary px-2.5 py-1 rounded inline-flex items-center gap-1 text-blue-100"
                >
                  {s.label} <ExternalLink className="w-3 h-3" />
                </a>
              ))}
            </div>
          </div>
          <div>
            <h4 className="text-white font-semibold text-sm mb-2 flex items-center gap-1.5">
              <Shield className="w-4 h-4 text-emerald-400" /> Privacy & Data Minimisation
            </h4>
            <p className="text-xs text-blue-200 leading-relaxed">
              This prototype does NOT collect or store Aadhaar numbers or access private government databases.
              Social category and personal fields are optional and protected with JWT & field encryption.
            </p>
          </div>
        </div>
        <div className="mt-6 pt-4 border-t border-white/10 text-xs text-blue-300 flex flex-col sm:flex-row justify-between gap-2">
          <span>Independent Informational Prototype — Not an Official Government Portal</span>
          <span>Final-Year AI/ML & Full-Stack Engineering Demonstration</span>
        </div>
      </div>
    </footer>
  );
}
