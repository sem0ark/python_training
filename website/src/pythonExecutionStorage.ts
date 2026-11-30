import type { StoredTestResult } from "./pythonExecutionView";

export interface StoredSession {
  id: string;
  code?: string;
  tests?: StoredTestResult[];
  benchmark?: { labels: unknown[]; datasets: unknown[] };
  memoryBenchmark?: { labels: unknown[]; datasets: unknown[] };
}

function openStorage(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open("python-execution", 1);
    request.onupgradeneeded = () =>
      request.result.createObjectStore("sessions", { keyPath: "id" });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

export async function loadSession(
  id: string,
): Promise<StoredSession | undefined> {
  const database = await openStorage();
  return new Promise((resolve, reject) => {
    const request = database
      .transaction("sessions", "readonly")
      .objectStore("sessions")
      .get(id);
    request.onsuccess = () =>
      resolve(request.result as StoredSession | undefined);
    request.onerror = () => reject(request.error);
  });
}

export async function saveSession(
  id: string,
  update: Partial<StoredSession>,
): Promise<void> {
  const database = await openStorage();
  return new Promise((resolve, reject) => {
    const transaction = database.transaction("sessions", "readwrite");
    const store = transaction.objectStore("sessions");
    const request = store.get(id);
    request.onsuccess = () => store.put({ ...request.result, ...update, id });
    transaction.oncomplete = () => resolve();
    transaction.onerror = () => reject(transaction.error);
  });
}

export async function clearSession(id: string): Promise<void> {
  const database = await openStorage();
  return new Promise((resolve, reject) => {
    const transaction = database.transaction("sessions", "readwrite");
    transaction.objectStore("sessions").delete(id);
    transaction.oncomplete = () => resolve();
    transaction.onerror = () => reject(transaction.error);
  });
}
