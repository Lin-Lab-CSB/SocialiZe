import { PUBLIC_API_BASE_URL } from "$env/static/public";

export const API_BASE_URL = (PUBLIC_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export const WS_BASE_URL = API_BASE_URL.startsWith("https://")
    ? API_BASE_URL.replace(/^https:\/\//, "wss://")
    : API_BASE_URL.replace(/^http:\/\//, "ws://");
