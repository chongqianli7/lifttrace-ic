import { createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";
import fs from "node:fs";
import assert from "node:assert/strict";
import { verifyReceipt } from "./guard.mjs";
const { network, address, transactions, reads } = JSON.parse(
  fs.readFileSync("evidence.json"),
);
const client = createClient({ chain: studionet });
assert.equal(network, 61999);
assert.equal(await client.getChainId(), network);
assert.equal(
  await client.getContractCode(address),
  fs.readFileSync("contract.py", "utf8"),
);
assert.equal(transactions[0].method, "deploy");
for (const item of transactions) {
  const tx = await client.getTransaction({ hash: item.hash });
  verifyReceipt(tx, item, address);
  console.log(item.method, item.hash, tx.statusName, tx.result_name);
}
for (const { method, args, expected } of reads) {
  const record = JSON.parse(
    await client.readContract({
      address,
      functionName: method,
      args,
      transactionHashVariant: "latest-final",
    }),
  );
  for (const [field, value] of Object.entries(expected))
    assert.deepEqual(record[field], value, method + "." + field);
  console.log(method, args.join(" "), "verified");
}
