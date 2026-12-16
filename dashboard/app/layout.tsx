import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Self-Healing Ops · AIOps 장애 예측·자동 복구",
  description: "장애 징후를 미리 감지하고 사람 개입 없이 자동 조치하는 AIOps 대시보드",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="ko"><body>{children}</body></html>;
}
