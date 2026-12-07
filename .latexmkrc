$pdf_mode = 1;                 # pdflatex
@default_files = ('main.tex');

# Run makeglossaries when the acronym or glossary entries change.
add_cus_dep('acn', 'acr', 0, 'makeglossaries');
add_cus_dep('glo', 'gls', 0, 'makeglossaries');
sub makeglossaries {
    return system('makeglossaries', $_[0]);
}
push @generated_exts, 'acn', 'acr', 'alg', 'glo', 'gls', 'glg', 'glsdefs', 'ist';
