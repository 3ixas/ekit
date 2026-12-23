import { readFileSync } from "node:fs";
import { buildRefundExport } from "./export.ts";

const rows = buildRefundExport(readFileSync(process.argv[2]!, "utf8"));
console.log("customer,currency,total_pence,refunds");
for (const row of rows) console.log(`${row.customerId},${row.currency},${row.totalPence},${row.refundCount}`);
