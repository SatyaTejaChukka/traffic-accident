/**
 * Vercel Serverless Function: GET /api/config
 * Exposes the backend API URL from Vercel Project Environment Variables to the frontend.
 * Checks BACKEND_API_URL, API_URL, NEXT_PUBLIC_API_URL, or VITE_API_URL.
 */
export default function handler(req, res) {
  const apiUrl = (
    process.env.BACKEND_API_URL ||
    process.env.API_URL ||
    process.env.NEXT_PUBLIC_API_URL ||
    process.env.VITE_API_URL ||
    ""
  ).trim().replace(/\/+$/, "");

  res.setHeader("Content-Type", "application/json");
  res.setHeader("Cache-Control", "no-store, no-cache, must-revalidate, proxy-revalidate");
  
  return res.status(200).json({
    apiUrl: apiUrl,
    source: apiUrl ? "vercel_environment_variable" : "not_configured"
  });
}
