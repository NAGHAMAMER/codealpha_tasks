import { Box } from "@mui/material";

import { colors } from "../theme";


function GreekPattern({ opacity = 1 }) {
  return (
    <Box
      aria-hidden="true"
      sx={{
        height: 12,
        width: "100%",
        opacity,
        backgroundColor: colors.aegean,
        backgroundImage: `
          repeating-linear-gradient(
            90deg,
            transparent 0,
            transparent 10px,
            ${colors.gold} 10px,
            ${colors.gold} 14px,
            transparent 14px,
            transparent 20px
          )
        `,
        borderBlock: `1px solid ${colors.gold}`,
      }}
    />
  );
}

export default GreekPattern;