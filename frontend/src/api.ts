export class ApiError extends Error {
  constructor(message:string, readonly status:number) { super(message); }
}

export async function api<T>(path:string, csrf?:string, payload?:unknown, method=payload===undefined?"GET":"POST", signal?:AbortSignal):Promise<T> {
  let response:Response;
  try {
    response = await fetch("/api/v1"+path, {
      method, credentials:"same-origin", cache:"no-store", signal,
      headers: {
        "Accept":"application/json",
        ...(payload===undefined?{}:{"Content-Type":"application/json"}),
        ...(csrf?{"X-CSRF-Token":csrf}:{})
      },
      body: payload===undefined ? undefined : JSON.stringify(payload)
    });
  } catch (error) {
    if (signal?.aborted) throw error;
    throw new ApiError("Cannot reach the local server. Check the connection, then reload before repeating any action.",0);
  }
  const data = response.status === 204 ? null : await response.json().catch(()=>null);
  if (!response.ok) {
    const message=typeof data?.detail==="string" ? data.detail :
      response.status===422 ? "Check your entries and try again." : "The server could not complete this action.";
    throw new ApiError(message,response.status);
  }
  if (method==="GET" && !data) throw new ApiError("Missing response. Check that the local Errata API is running.",500);
  return data;
}
export const messageOf = (e:unknown) => e instanceof ApiError ? e.message : "The workspace could not load. Please try again.";
