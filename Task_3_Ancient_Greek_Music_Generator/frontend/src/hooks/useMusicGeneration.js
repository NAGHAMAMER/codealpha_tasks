import { useCallback, useState } from "react";

import { generateMelody } from "../services/api";


function useMusicGeneration() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const generate = useCallback(async (settings) => {
    setLoading(true);
    setError("");

    try {
      const generatedResult = await generateMelody(
        settings,
      );

      setResult(generatedResult);

      return generatedResult;
    } catch (requestError) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : "Melody generation failed.";

      setError(message);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  const clearError = useCallback(() => {
    setError("");
  }, []);

  return {
    result,
    loading,
    error,
    generate,
    clearError,
  };
}

export default useMusicGeneration;