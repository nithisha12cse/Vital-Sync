const hre = require("hardhat");

async function main() {
  const OrganPredict = await hre.ethers.getContractFactory("OrganPredict");
  const organPredict = await OrganPredict.deploy();

  await organPredict.waitForDeployment();

  console.log("OrganPredict deployed to:", await organPredict.getAddress());
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
