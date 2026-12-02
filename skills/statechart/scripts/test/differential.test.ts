import { createRequire } from "node:module";
import { test } from "node:test";

const require = createRequire(import.meta.url);
let fastCheckAvailable = true;
try {
  require.resolve("fast-check");
} catch {
  fastCheckAvailable = false;
}

if (fastCheckAvailable) {
  await import("./differential.impl.ts");
} else {
  test(
    "the compiler answers each rule as plain TLC does for generated models",
    { skip: "install fast-check beside skills/statechart/scripts/package.json to run the differential oracle" },
    () => {},
  );
}
