import React, { useEffect } from 'react';
import { useLocation } from 'react-router-dom';

export interface SEOProps {
  title?: string;
  description?: string;
  canonical?: string;
  ogType?: 'website' | 'article';
  ogImage?: string;
  noindex?: boolean;
}

const DEFAULT_TITLE = 'TrafficSense AI — Intelligent Traffic Pattern Analysis & Forecasting';
const DEFAULT_DESCRIPTION =
  'High-precision machine learning forecasting, congestion alerts, and spatial flow analytics for urban intersections based on Pune heterogeneous traffic observations.';
const DEFAULT_IMAGE = '/og-preview.png';
const SITE_NAME = 'TrafficSense AI';

export const SEO: React.FC<SEOProps> = ({
  title,
  description = DEFAULT_DESCRIPTION,
  canonical,
  ogType = 'website',
  ogImage = DEFAULT_IMAGE,
  noindex = false,
}) => {
  const location = useLocation();
  const fullTitle = title ? `${title} | TrafficSense AI` : DEFAULT_TITLE;
  const canonicalUrl = canonical || `${window.location.origin}${location.pathname}`;
  const fullImageUrl = ogImage.startsWith('http') ? ogImage : `${window.location.origin}${ogImage}`;

  useEffect(() => {
    // 1. Page Title
    document.title = fullTitle;

    // Helper to update or create a meta tag
    const setMeta = (nameAttr: string, key: string, content: string) => {
      let element = document.querySelector(`meta[${nameAttr}="${key}"]`);
      if (!element) {
        element = document.createElement('meta');
        element.setAttribute(nameAttr, key);
        document.head.appendChild(element);
      }
      element.setAttribute('content', content);
    };

    // Helper to update or create a link tag
    const setLink = (rel: string, href: string) => {
      let element = document.querySelector(`link[rel="${rel}"]`);
      if (!element) {
        element = document.createElement('link');
        element.setAttribute('rel', rel);
        document.head.appendChild(element);
      }
      element.setAttribute('href', href);
    };

    // 2. Standard Meta Tags
    setMeta('name', 'description', description);
    setMeta('name', 'robots', noindex ? 'noindex, nofollow' : 'index, follow');

    // 3. Open Graph (OG) Tags
    setMeta('property', 'og:site_name', SITE_NAME);
    setMeta('property', 'og:title', fullTitle);
    setMeta('property', 'og:description', description);
    setMeta('property', 'og:url', canonicalUrl);
    setMeta('property', 'og:type', ogType);
    setMeta('property', 'og:image', fullImageUrl);

    // 4. Twitter Card Tags
    setMeta('name', 'twitter:card', 'summary_large_image');
    setMeta('name', 'twitter:title', fullTitle);
    setMeta('name', 'twitter:description', description);
    setMeta('name', 'twitter:image', fullImageUrl);

    // 5. Canonical URL
    setLink('canonical', canonicalUrl);
  }, [fullTitle, description, canonicalUrl, fullImageUrl, ogType, noindex]);

  return null;
};
