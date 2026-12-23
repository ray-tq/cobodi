# CB-001-004D-GIT · decisions
|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Before 004E|Recovery|Personal public cobodi, main and develop, feature and fix branches, Actions|Trace history|Local archives|Public source only|Disclosure risk|Approved|
|Architect Recommendation|Public exposure|Privacy|Local scan, public docs and synthetic examples|Exclude records|Publish snapshots|Private notes stay local|Separate maintenance|Adopted|
|Architect Recommendation|Solo maintainer|Review|PR, CI, protected branches, alpha and checkpoint tags|Rollback|Direct commits|Traceable releases|Additional checks|Requested|
|User Requirement|Device loss|Local recovery|Encrypted backup and restore|Preserve local control|Cloud|No hosting|User manages password|Implemented|
|Engineering Decision|Live writes|Consistency|SQLite online copy, scrypt and AES-GCM, in-memory validation, safety copy|Authentication and rollback|File copy|Single process|Memory overhead|Implemented|
|Engineering Decision|Credential separation|Account safety|Exclude vault and reject secret-bearing records, compare all connection IDs|Avoid cross-account restore|Import everything|May require reauthorization|No cross-device merge|Implemented|
|Architect Recommendation|Retention|Repeatable recovery|Optional daily and pre-upgrade snapshots, 7 daily and 4 weekly, explicit cleanup|Avoid silent deletion|Automatic purge|Windows DPAPI|Disk usage|Configurable|
|Technical Constraint|Automation|Local operation|Windows worker only, single process, UTC days|No hosted service|External scheduler|Host must run|Missed offline days|Documented|
|Engineering Decision|Public history|Privacy|Use neutral project author and CRLF normalization, keep internal docs ignored|No personal author metadata|Publish prior notes|Reviewed manifest|Manual updates|Adopted|
|Open Question|Distribution|Ownership|License pending, exclude uncertain assets, verify platform rules before relying on protection|Avoid assuming grants|Apply default license|No grant selected|Limited reuse|Open|
|Open Question|Local operations|Recovery|Owner selects recovery phrase and local subfolder|No shared secrets|Fixed password|Manual configuration|Loss risk|Open|

## Windows ↔ macOS
|Class|Trigger|Need|Decision|Reason|Alternative|Impact|Trade-off|Status|
|---|---|---|---|---|---|---|---|---|
|User Requirement|Two computers|Continue development|Shared Git branch and handoff|Recover context|Chat only|Portable context|Manual updates|Implemented|
|Architect Recommendation|OS-bound secrets|Secure startup|OS vault, CI across three OSes, portable backup|Keep local control|Copy profile|Separate authentication|No session transfer|Mock tested|
|Technical Constraint|Windows DPAPI|Preserve authorization|No cross-OS decryption|Git omits DB and chats|Copy runtime|Independent profiles|Setup per device|Documented|
|Engineering Decision|Keychain|No plaintext|keyring 25.7.0 macOS backend, AES-GCM, shared Python bootstrap|Keep Windows unchanged|Shell secret arguments|Requires login Keychain|Device verification pending|Implemented|
|Engineering Decision|Different IDs|Preserve owner|Restore only to new offline archive across hosts|No account mixing|Merge into live DB|Read-only view|No continuous sync|Synthetic tested|
|Open Question|Owner Mac|Final verification|Confirm hardware, authorization and transfer destination|Cannot infer remotely|Assume compatibility|Owner review|Live validation pending|Open|
