import {
  afterEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

import {
  buildApiUrl,
  generateMelody,
} from "./api";


afterEach(() => {
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});


describe("music API client", () => {
  it("sends generation settings to the backend", async () => {
    const payload = {
      event_count: 64,
      root_midi: 64,
      tempo_bpm: 84,
      creativity: 0.85,
      random_seed: 2026,
      historical_seed_index: 0,
    };

    const backendResult = {
      generation_id: "test-id",
      event_count: 64,
      events: [],
    };

    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: vi.fn().mockResolvedValue(
        backendResult,
      ),
    });

    vi.stubGlobal("fetch", fetchMock);

    const result = await generateMelody(payload);

    expect(result).toEqual(backendResult);

    expect(fetchMock).toHaveBeenCalledWith(
      "http://127.0.0.1:8004/api/generations",
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify(payload),
      }),
    );
  });

  it("throws the backend error message", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        json: vi.fn().mockResolvedValue({
          detail: "Generation failed.",
        }),
      }),
    );

    await expect(
      generateMelody({}),
    ).rejects.toThrow("Generation failed.");
  });

  it("builds absolute download URLs", () => {
    expect(
      buildApiUrl("/api/generations/test/midi"),
    ).toBe(
      "http://127.0.0.1:8004/api/generations/test/midi",
    );
  });
});