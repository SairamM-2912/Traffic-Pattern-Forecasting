/**
 * TrafficSense AI - Privacy-Preserving Analytics & Telemetry Abstraction
 * 
 * Strictly respects user consent. If the user has not explicitly consented
 * to Analytics in the Cookie Settings, events are discarded without network calls.
 */

export interface AnalyticsConsent {
  essential: boolean;
  functional: boolean;
  analytics: boolean;
  timestamp: string;
}

const CONSENT_STORAGE_KEY = 'trafficsense_cookie_consent';

export function getCookieConsent(): AnalyticsConsent | null {
  try {
    const raw = localStorage.getItem(CONSENT_STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as AnalyticsConsent;
  } catch {
    return null;
  }
}

export function setCookieConsent(consent: Omit<AnalyticsConsent, 'timestamp'>): void {
  try {
    const payload: AnalyticsConsent = {
      ...consent,
      timestamp: new Date().toISOString(),
    };
    localStorage.setItem(CONSENT_STORAGE_KEY, JSON.stringify(payload));
    window.dispatchEvent(new CustomEvent('trafficsense_consent_updated', { detail: payload }));
  } catch (err) {
    console.warn('Failed to save cookie consent preference', err);
  }
}

/**
 * Track an internal UI or analytical event if and only if consent is granted.
 */
export function trackEvent(category: string, action: string, label?: string, value?: number): void {
  const consent = getCookieConsent();
  if (!consent || !consent.analytics) {
    // Analytics rejected or not yet decided; do not emit tracking calls
    return;
  }

  // Ready for integration with privacy-first self-hosted analytics (e.g. Plausible / Umami)
  if (import.meta.env.DEV) {
    console.debug(`[Analytics Event] ${category} :: ${action}`, { label, value });
  }
}

/**
 * Track page view with consent verification.
 */
export function trackPageView(path: string): void {
  const consent = getCookieConsent();
  if (!consent || !consent.analytics) {
    return;
  }

  if (import.meta.env.DEV) {
    console.debug(`[Analytics PageView] ${path}`);
  }
}
