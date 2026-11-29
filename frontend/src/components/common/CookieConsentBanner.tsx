import React, { useState, useEffect } from 'react';
import { Cookie, Settings } from 'lucide-react';
import { getCookieConsent, setCookieConsent } from '../../utils/analytics';
import { CookieSettingsModal } from './CookieSettingsModal';

export const CookieConsentBanner: React.FC = () => {
  const [isVisible, setIsVisible] = useState<boolean>(false);
  const [modalOpen, setModalOpen] = useState<boolean>(false);

  useEffect(() => {
    const existing = getCookieConsent();
    if (!existing) {
      const timer = setTimeout(() => setIsVisible(true), 1000);
      return () => clearTimeout(timer);
    }
  }, []);

  const handleAcceptAll = () => {
    setCookieConsent({
      essential: true,
      functional: true,
      analytics: true,
    });
    setIsVisible(false);
  };

  const handleRejectNonEssential = () => {
    setCookieConsent({
      essential: true,
      functional: false,
      analytics: false,
    });
    setIsVisible(false);
  };

  if (!isVisible && !modalOpen) return null;

  return (
    <>
      {isVisible && (
        <aside
          role="region"
          aria-label="Cookie consent banner"
          className="fixed bottom-4 left-4 right-4 md:left-auto md:right-6 md:max-w-xl z-40 bg-white border border-slate-200 rounded-lg p-5 shadow-elevated text-slate-800"
        >
          <div className="flex items-start gap-3.5">
            <div className="w-10 h-10 rounded-lg bg-[#E6F4F5] border border-[#B8E0E3] text-[#167D83] flex items-center justify-center shrink-0">
              <Cookie className="w-5 h-5" />
            </div>

            <div className="space-y-3 flex-1 min-w-0">
              <div>
                <h4 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
                  <span>Privacy & Cookie Preferences</span>
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
                    GDPR / CCPA Ready
                  </span>
                </h4>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed">
                  TrafficSense AI utilizes strictly essential cookies to maintain application stability, security, and UI telemetry. You may customize your functional and analytics preferences anytime.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2 pt-1">
                <button
                  onClick={handleAcceptAll}
                  className="px-3.5 py-1.5 rounded-md bg-[#167D83] hover:bg-[#126469] text-white font-medium text-xs transition-colors shadow-xs cursor-pointer"
                >
                  Accept All
                </button>
                <button
                  onClick={handleRejectNonEssential}
                  className="px-3.5 py-1.5 rounded-md bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 text-xs font-medium transition-colors cursor-pointer"
                >
                  Essential Only
                </button>
                <button
                  onClick={() => setModalOpen(true)}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-[#167D83] hover:bg-[#E6F4F5] text-xs font-medium transition-colors cursor-pointer"
                >
                  <Settings className="w-3.5 h-3.5" />
                  <span>Customize</span>
                </button>
                <a
                  href="/privacy-policy"
                  className="text-xs text-slate-500 hover:text-slate-700 underline ml-auto py-1"
                >
                  Privacy Policy
                </a>
              </div>
            </div>
          </div>
        </aside>
      )}

      {/* Granular Modal */}
      <CookieSettingsModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onSaved={() => setIsVisible(false)}
      />
    </>
  );
};
