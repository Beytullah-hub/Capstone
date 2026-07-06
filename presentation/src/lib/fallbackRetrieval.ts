// API yoksa devreye giren yerel eslestirme: mesaji en yakin demo vakasina baglar.
import { demoCases, DemoCase } from '../data/demoCases';

const keywords: Record<string, string[]> = {
  'roaming-high': ['yurt', 'roaming', 'yurtdışı', 'yurtdisi', 'abroad'],
  'coverage-medium': ['çekmiyor', 'cekmiyor', 'sinyal', 'kapsama', 'şebeke', 'sebeke'],
  'billing-low': ['fatura', 'ücret', 'ucret', 'kalem', 'kesinti'],
};

export function fallbackMatch(message: string): DemoCase {
  const m = message.toLowerCase();
  let best: { id: string; hits: number } = { id: 'roaming-high', hits: 0 };
  for (const [id, kws] of Object.entries(keywords)) {
    const hits = kws.filter((k) => m.includes(k)).length;
    if (hits > best.hits) best = { id, hits };
  }
  return demoCases.find((c) => c.id === best.id) ?? demoCases[0];
}
