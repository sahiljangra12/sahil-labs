/** Which commit is online. The live check reads it, so a green push is never mistaken for a finished release. */
export const GET = () => new Response(JSON.stringify({ commit: process.env.GITHUB_SHA_BUILT || process.env.GITHUB_SHA || 'local' }), { headers: { 'Content-Type': 'application/json' } });
