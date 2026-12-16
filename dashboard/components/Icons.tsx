import { Network, Server, Boxes, ShieldAlert, BrainCircuit } from "lucide-react";
import type { Domain } from "@/lib/types";

export const DomainIcon = ({ d, size = 18 }: { d: Domain; size?: number }) => {
  const P = { network: Network, server: Server, kubernetes: Boxes, security: ShieldAlert, ai: BrainCircuit }[d];
  return <P size={size} aria-hidden />;
};
