## Summary

<!-- Briefly explain what this pull request changes. -->

## Motivation

<!-- Explain why this change is needed and which problem it solves. -->

## Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Parser compatibility update
- [ ] Excel report update
- [ ] Test improvement
- [ ] Refactoring
- [ ] Other

## RedCheck Compatibility

<!-- Describe which RedCheck version or XML schema is affected. -->

- RedCheck version or schema:
- Legacy RedCheck 2022 behaviour affected: Yes / No
- Backward compatible: Yes / No / Not applicable

## Testing

<!-- Describe how the change was tested. -->

- [ ] Full test suite passed
- [ ] CLI was tested with synthetic XML
- [ ] Expected Excel output was generated
- [ ] Malformed or incomplete XML was tested
- [ ] Existing synthetic fixtures still pass
- [ ] Temporary generated files were removed

## Test Data

- [ ] No real RedCheck reports are included
- [ ] No real vulnerability scan results are included
- [ ] No real hostnames, IP addresses, or infrastructure names are included
- [ ] New XML fixtures contain only synthetic data
- [ ] Generated Excel files are not committed

## Output Changes

<!-- Complete this section if generated Excel reports are affected. -->

- Affected workbook or worksheet:
- Columns added, removed, or renamed:
- Row ordering changed: Yes / No
- Comparison or deduplication logic changed: Yes / No
- Existing automation affected: Yes / No / Unknown

## Dependencies

- [ ] No new dependencies were added
- [ ] New dependencies are justified in the pull request description
- [ ] Dependency changes were tested with the full test suite

## Documentation

- [ ] Compatibility documentation was updated
- [ ] Output documentation was updated
- [ ] CLI documentation was updated
- [ ] Documentation changes are not required

## Security and Privacy

- [ ] No passwords, tokens, private keys, or secrets are included
- [ ] No customer or organization information is included
- [ ] No real scan reports or generated reports containing real data are included
- [ ] Logs and screenshots were checked for sensitive information

## Checklist

- [ ] The pull request contains one focused change
- [ ] A regression test was added for a bug fix where practical
- [ ] A synthetic fixture was added for a new XML structure where necessary
- [ ] Existing legacy behaviour is preserved unless intentionally changed
- [ ] Automated checks pass
