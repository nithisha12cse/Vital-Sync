// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract OrganPredict {
    struct Patient {
        string name;
        uint age;
        string bloodGroup;
        string organNeeded;
        bool isVerified;
    }

    struct Donor {
        string name;
        uint age;
        string bloodGroup;
        string organDonated;
        bool isAvailable;
    }

    mapping(address => Patient) public patients;
    mapping(address => Donor) public donors;
    address public admin;

    event PatientRegistered(address indexed patient, string name, string organNeeded);
    event DonorRegistered(address indexed donor, string name, string organDonated);
    event OrganMatched(address indexed patient, address indexed donor, string organ);

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin can perform this action.");
        _;
    }

    constructor() {
        admin = msg.sender;
    }

    function registerPatient(string memory _name, uint _age, string memory _bloodGroup, string memory _organNeeded) public {
        patients[msg.sender] = Patient(_name, _age, _bloodGroup, _organNeeded, false);
        emit PatientRegistered(msg.sender, _name, _organNeeded);
    }

    function registerDonor(string memory _name, uint _age, string memory _bloodGroup, string memory _organDonated) public {
        donors[msg.sender] = Donor(_name, _age, _bloodGroup, _organDonated, true);
        emit DonorRegistered(msg.sender, _name, _organDonated);
    }

    function verifyPatient(address _patient) public onlyAdmin {
        patients[_patient].isVerified = true;
    }

    function matchOrgan(address _patient, address _donor) public onlyAdmin {
        require(patients[_patient].isVerified, "Patient is not verified.");
        require(donors[_donor].isAvailable, "Donor is not available.");
        require(
            keccak256(bytes(patients[_patient].bloodGroup)) == keccak256(bytes(donors[_donor].bloodGroup)) &&
            keccak256(bytes(patients[_patient].organNeeded)) == keccak256(bytes(donors[_donor].organDonated)),
            "No match found."
        );

        donors[_donor].isAvailable = false;
        emit OrganMatched(_patient, _donor, donors[_donor].organDonated);
    }
}
