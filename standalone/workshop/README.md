# Nomad Wheels 1.0.1 · private Workshop update

[Listing](workshop.txt) · [Change notes](change-notes.txt) · [Compatibility](vehicles.md) · [Independence audit](AUDIT.md)

The offline template stays private and ID-free. The local Steam submission folder retains the existing [Workshop item](https://steamcommunity.com/sharedfiles/filedetails/?id=3862525947). The preparation script does not submit updates. Use only the standalone build from the private rewrite branch.

## Reproduce locally

From the repository root on the development Mac, run the following.

1. Run `python3 -B standalone/vehicle_sources.py /private/tmp/nomad-vehicles.json` to refresh declaration evidence outside the checkout.
2. Run `python3 -B standalone/audit.py` to rebuild and print the source review. Compare to review.json and review all changes manually.
3. Run `python3 -B standalone/prepare_workshop.py` for an offline draft under .local/Workshop/NomadWheels. It tests the standalone build and checks the exact candidate hash and audit results.
4. To prepare the local in-game draft, use `python3 -B standalone/prepare_workshop.py --destination "$HOME/Zomboid/Workshop/NomadWheels"`. It refuses to replace a different folder or a draft that has acquired an ID.

The game reads workshop.txt and preview.png at the draft root. Contents/mods/NomadWheels has only 42 and common. The 256 px preview doubles as poster.png. The two optional 1600 × 900 layout plates and the full cover stay in this private source directory. Use the plates as diagrams, never as gameplay screenshots.

## Playtest record

The player confirmed saving and reloading inside a van on development build 293d655. The regular Deck then loaded Workshop 1.0.0 with the local copy disabled. Van entry succeeded. The locker change in 1.0.1 needs separate checks in Sandbox and in the Doe Valley challenge. Living World remains separate.

The automated tests cover the registry, power and recovery with simulated game objects. A fresh ordinary Sandbox world with only Nomad Wheels and a vanilla Step Van is the most useful remaining check. Confirm the world loads vehicle_interior_basements without relying on a challenge or another mod, enter, leave supplies, reload and exit. Check two identical vans retain different contents, try a trailer on tow power and compare a charged battery to a flat one. Verify blocked returns and nearby room isolation. Record only results actually observed.

## Gallery and submission

For the real screenshot gallery, use the rewrite on a new world. Capture the parked Complete Repair van with its entry action, the full aisle and six crates, and one contrasting interior such as the Flying Cloud galley. Hide debug overlays and personal information. No old-fork screenshots are suitable evidence for this build.

Review the compatibility data in AUDIT.md and confirm the wording and artwork before authorizing any submission. Keep updates private until separately approved. Test a new world from a subscription with the local copy disabled before separately approving public visibility. The two builds share an ID and map name. Loading both obscures which one is working.
