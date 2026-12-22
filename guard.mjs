import { abi } from "genlayer-js";
export function verifyReceipt(tx, intent, address) {
  const { hash, signer, method, args } = intent;
  const same = (a, b) => a?.toLowerCase() === b.toLowerCase();
  if (
    !same(tx.hash, hash) ||
    !same(tx.sender, signer) ||
    !same(tx.recipient, address) ||
    tx.leader_only !== false ||
    !(Number(tx.num_of_initial_validators) >= 3)
  )
    throw Error("Receipt identity mismatch");
  if (method !== "deploy") {
    const bytes = abi.calldata.encode(
      abi.calldata.makeCalldataObject(method, args),
    );
    const raw = tx.data?.calldata?.raw;
    if (
      !raw ||
      bytes.length !== raw.length ||
      !bytes.every((v, i) => v === raw[i])
    )
      throw Error("Unexpected contract call");
  }
  if (tx.statusName !== "FINALIZED") throw Error("Still awaiting finality");
  if (
    tx.result_name !== "MAJORITY_AGREE" ||
    tx.txExecutionResultName !== "FINISHED_WITH_RETURN"
  )
    throw Object.assign(
      Error("Finalized without a successful execution. Inspect the receipt."),
      { terminal: true },
    );
}
