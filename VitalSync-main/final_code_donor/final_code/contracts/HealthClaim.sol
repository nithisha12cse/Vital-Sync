// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract HealthClaim {
    struct Claim {
        uint256 id;
        address patient;
        string details; // Hash of medical records
        string documentHash; // Hash of uploaded documents
        bool isVerified;
    }

    mapping(uint256 => Claim) public claims;
    uint256 public claimCounter;
    
    event ClaimSubmitted(uint256 id, address indexed patient, string details, string documentHash);
    event ClaimVerified(uint256 id, address indexed verifier);

    modifier onlyPatient(uint256 _id) {
        require(msg.sender == claims[_id].patient, "Only the patient can modify this claim.");
        _;
    }

    function submitClaim(string memory _details, string memory _documentHash) public {
        claimCounter++;
        claims[claimCounter] = Claim(claimCounter, msg.sender, _details, _documentHash, false);

        emit ClaimSubmitted(claimCounter, msg.sender, _details, _documentHash);
    }

    function verifyClaim(uint256 _id) public {
        require(_id <= claimCounter, "Invalid claim ID.");
        claims[_id].isVerified = true;

        emit ClaimVerified(_id, msg.sender);
    }

    function getClaim(uint256 _id) public view returns (uint256, address, string memory, string memory, bool) {
        Claim memory claim = claims[_id];
        return (claim.id, claim.patient, claim.details, claim.documentHash, claim.isVerified);
    }
}
