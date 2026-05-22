import AsyncStorage from "@react-native-async-storage/async-storage";
import * as FileSystem from "expo-file-system/legacy";
import { Platform } from "react-native";

const HISTORY_KEY = "plant_recon_history";
const HISTORY_DIR = `${FileSystem.documentDirectory}plant_history/`;
const MAX_ENTRIES = 50;

async function ensureDir() {
  const { exists } = await FileSystem.getInfoAsync(HISTORY_DIR);
  if (!exists) {
    await FileSystem.makeDirectoryAsync(HISTORY_DIR, { intermediates: true });
  }
}

// On web, blob: URIs are session-scoped — convert to base64 data URI for persistence.
// On native, copy file to documentDirectory.
async function persistImage(sourceUri) {
  if (Platform.OS === "web") {
    const res = await fetch(sourceUri);
    const blob = await res.blob();
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }
  try {
    await ensureDir();
    const dest = `${HISTORY_DIR}plant_${Date.now()}.jpg`;
    await FileSystem.copyAsync({ from: sourceUri, to: dest });
    return dest;
  } catch {
    // content:// URIs (Android) or temp paths may not be copyable — use as-is
    return sourceUri;
  }
}

export async function saveAnalysis({ imageUri, species, health }) {
  const savedImageUri = await persistImage(imageUri);

  const entry = {
    id: String(Date.now()),
    date: new Date().toISOString(),
    imageUri: savedImageUri,
    species,
    health,
  };

  const existing = await loadHistory();
  const updated = [entry, ...existing].slice(0, MAX_ENTRIES);
  await AsyncStorage.setItem(HISTORY_KEY, JSON.stringify(updated));
  return entry;
}

export async function loadHistory() {
  try {
    const raw = await AsyncStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

export async function deleteEntry(id) {
  const history = await loadHistory();
  const entry = history.find((e) => e.id === id);

  if (entry && Platform.OS !== "web" && entry.imageUri?.startsWith("file://")) {
    try {
      await FileSystem.deleteAsync(entry.imageUri, { idempotent: true });
    } catch (_) {}
  }

  const updated = history.filter((e) => e.id !== id);
  await AsyncStorage.setItem(HISTORY_KEY, JSON.stringify(updated));
}
