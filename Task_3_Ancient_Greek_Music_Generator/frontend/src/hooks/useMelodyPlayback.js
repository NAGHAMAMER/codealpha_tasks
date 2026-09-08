import { useCallback, useEffect, useRef, useState } from "react";
import * as Tone from "tone";


function useMelodyPlayback() {
  const synthRef = useRef(null);
  const partRef = useRef(null);
  const timeoutRef = useRef(null);

  const [playing, setPlaying] = useState(false);

  const stop = useCallback(() => {
    const transport = Tone.getTransport();

    transport.stop();
    transport.cancel();

    partRef.current?.dispose();
    synthRef.current?.dispose();

    partRef.current = null;
    synthRef.current = null;

    if (timeoutRef.current) {
      window.clearTimeout(timeoutRef.current);
      timeoutRef.current = null;
    }

    setPlaying(false);
  }, []);

  const play = useCallback(
    async (events, tempoBpm) => {
      if (!events?.length) {
        return;
      }

      stop();
      await Tone.start();

      const beatSeconds = 60 / tempoBpm;
      let currentTime = 0;

      const scheduledEvents = events.map(
        (event, index) => {
          if (index > 0) {
            currentTime += event.step * beatSeconds;
          }

          return {
            time: currentTime,
            midi: event.absolute_midi,
            duration: Math.max(
              0.08,
              event.duration * beatSeconds,
            ),
          };
        },
      );

      const synth = new Tone.PolySynth(
        Tone.Synth,
        {
          oscillator: {
            type: "triangle8",
          },
          envelope: {
            attack: 0.01,
            decay: 0.25,
            sustain: 0.25,
            release: 1.1,
          },
        },
      ).toDestination();

      synth.volume.value = -8;

      const part = new Tone.Part(
        (time, event) => {
          synth.triggerAttackRelease(
            Tone.Frequency(
              event.midi,
              "midi",
            ).toFrequency(),
            event.duration,
            time,
          );
        },
        scheduledEvents,
      );

      synthRef.current = synth;
      partRef.current = part;

      const transport = Tone.getTransport();

      part.start(0);
      transport.start("+0.05");

      setPlaying(true);

      const lastEvent =
        scheduledEvents[scheduledEvents.length - 1];

      const totalSeconds =
        lastEvent.time + lastEvent.duration + 0.5;

      timeoutRef.current = window.setTimeout(
        stop,
        totalSeconds * 1000,
      );
    },
    [stop],
  );

  useEffect(() => stop, [stop]);

  return {
    playing,
    play,
    stop,
  };
}

export default useMelodyPlayback;