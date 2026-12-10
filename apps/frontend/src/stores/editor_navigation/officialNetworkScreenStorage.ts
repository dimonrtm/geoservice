const officialNetworkSessionKey = "geoservice:official-network-session";

export function readOfficialNetworkSession(): string | null {
  try {
    return window.sessionStorage.getItem(officialNetworkSessionKey);
  } catch {
    return null;
  }
}

export function storeOfficialNetworkSession(sessionId: string | null): void {
  try {
    if (sessionId === null)
      window.sessionStorage.removeItem(officialNetworkSessionKey);
    else window.sessionStorage.setItem(officialNetworkSessionKey, sessionId);
  } catch {
    // Navigation still works in memory when browser storage is unavailable.
  }
}
