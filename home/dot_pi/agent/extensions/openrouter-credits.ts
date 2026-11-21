import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

async function fetchCredits(ctx: any): Promise<string> {
  const key = (await ctx.modelRegistry.getProviderAuth("openrouter"))?.auth.apiKey ?? process.env.OPENROUTER_API_KEY;
  if (!key) return "not logged in";
  const res = await fetch("https://openrouter.ai/api/v1/credits", {
    headers: { Authorization: `Bearer ${key}` },
  });
  if (!res.ok) return `error ${res.status}`;
  const { data } = (await res.json()) as { data: { total_credits: number; total_usage: number } };
  return `$${(data.total_credits - data.total_usage).toFixed(2)}`;
}

export default function (pi: ExtensionAPI) {
  const refresh = async (ctx: any) => {
    try {
      ctx.ui.setStatus("or-credits", `OR: ${await fetchCredits(ctx)}`);
    } catch (e) {
      ctx.ui.setStatus("or-credits", "OR: unavailable");
    }
  };

  pi.on("session_start", async (_e, ctx) => refresh(ctx));
  pi.on("turn_end", async (_e, ctx) => refresh(ctx));

  pi.registerCommand("credits", {
    description: "Show remaining OpenRouter credits",
    handler: async (_args, ctx) => {
      ctx.ui.notify(`OpenRouter credits left: ${await fetchCredits(ctx)}`, "info");
    },
  });
}
