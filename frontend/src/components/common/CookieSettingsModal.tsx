import React, { useState } from 'react';
import { X, ShieldCheck, Check, Sliders, Info } from 'lucide-react';
import { getCookieConsent, setCookieConsent } from '../../utils/analytics';

interface CookieSettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSaved?: () => void;
}

export const CookieSettingsModal: React.FC<CookieSettingsModalProps> = ({
  isOpen,
  onClose,
  onSaved,
}) => {
  const current = getCookieConsent() || {
    essential: true,
    functional: true,
    analytics: false,
    timestamp: '',
  };

  const [functional, setFunctional] = useState<boolean>(current.functional);
  const [analytics, setAnalytics] = useState<boolean>(current.analytics);

  if (!isOpen) return null;

  const handleSave = () => {
    setCookieConsent({
      essential: true,
      functional,
      analytics,
    });
    if (onSaved) onSaved();
    onClose();
  };

  const handleAcceptAll = () => {
    setCookieConsent({
      essential: true,
      functional: true,
      analytics: true,
    });
    setFunctional(true);
    setAnalytics(true);
    if (onSaved) onSaved();
    onClose();
  };

  const handleRejectAll = () => {
    setCookieConsent({
      essential: true,
      functional: false,
      analytics: false,
    });
    setFunctional(false);
    setAnalytics(false);
    if (onSaved) onSaved();
    onClose();
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/40 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-labelledby="cookie-settings-title"
    >
      <div className="bg-white border border-slate-200 rounded-lg w-full max-w-lg shadow-elevated p-6 relative space-y-5 text-slate-800">
        {/* Header */}
        <div className="flex items-center justify-between pb-3.5 border-b border-slate-100">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-md bg-[#E6F4F5] border border-[#B8E0E3] text-[#167D83] flex items-center justify-center">
              <Sliders className="w-4 h-4" />
            </div>
            <div>
              <h3 id="cookie-settings-title" className="text-base font-semibold text-slate-900">
                Privacy & Cookie Preferences
              </h3>
              <p className="text-xs text-slate-500">
                Configure your data and telemetry preferences
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 p-1.5 rounded-md hover:bg-slate-100 transition-colors cursor-pointer"
            aria-label="Close cookie settings"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Categories */}
        <div className="space-y-3.5 max-h-[55vh] overflow-y-auto pr-1">
          {/* Strictly Necessary */}
          <div className="p-3.5 rounded-md bg-slate-50 border border-slate-200 space-y-1.5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
                <span className="text-xs font-semibold text-slate-900">Strictly Necessary</span>
              </div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-50 border border-emerald-200 text-emerald-800">
                Always Active
              </span>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Essential for system operation, security safeguards, CSRF verification, and preserving your privacy choices.
            </p>
          </div>

          {/* Functional */}
          <div className="p-3.5 rounded-md bg-slate-50 border border-slate-200 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-900">Functional & Layout Preferences</span>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={functional}
                  onChange={(e) => setFunctional(e.target.checked)}
                  className="sr-only peer"
                />
                <div className="w-8 h-4 bg-slate-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-3 after:w-3 after:transition-all peer-checked:bg-[#167D83]"></div>
              </label>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Preserves active junction filters, interface density, and analytical chart scale configurations.
            </p>
          </div>

          {/* Analytics */}
          <div className="p-3.5 rounded-md bg-slate-50 border border-slate-200 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-900">Analytics & Performance Diagnostics</span>
              <label className="relative inline-flex items-center cursor-pointer">
                <input
                  type="checkbox"
                  checked={analytics}
                  onChange={(e) => setAnalytics(e.target.checked)}
                  className="sr-only peer"
                />
                <div className="w-8 h-4 bg-slate-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-3 after:w-3 after:transition-all peer-checked:bg-[#167D83]"></div>
              </label>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Helps us assess model compute latency and forecast rendering performance without selling data to ad brokers.
            </p>
          </div>
        </div>

        {/* Notice */}
        <div className="flex items-start gap-2 p-2.5 rounded-md bg-blue-50 border border-blue-200 text-[11px] text-blue-900">
          <Info className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
          <span>
            Preferences can be updated anytime in the application footer. Read our{' '}
            <a href="/privacy-policy" className="text-[#167D83] underline font-medium">
              Privacy Policy
            </a>.
          </span>
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-2.5 pt-2 border-t border-slate-100">
          <div className="flex items-center gap-2 w-full sm:w-auto">
            <button
              onClick={handleRejectAll}
              className="flex-1 sm:flex-none px-3 py-1.5 rounded-md bg-slate-100 hover:bg-slate-200 text-xs font-medium text-slate-700 transition-colors cursor-pointer"
            >
              Reject Non-Essential
            </button>
            <button
              onClick={handleAcceptAll}
              className="flex-1 sm:flex-none px-3 py-1.5 rounded-md bg-slate-100 hover:bg-slate-200 text-xs font-medium text-slate-700 transition-colors cursor-pointer"
            >
              Accept All
            </button>
          </div>

          <button
            onClick={handleSave}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-4 py-1.5 rounded-md bg-[#167D83] hover:bg-[#126469] text-white font-medium text-xs transition-colors shadow-xs cursor-pointer"
          >
            <Check className="w-3.5 h-3.5 stroke-[2.5]" />
            <span>Save Preferences</span>
          </button>
        </div>
      </div>
    </div>
  );
};
