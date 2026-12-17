(target "sys.shen")

(insert-after bifrost-check-thaw thaw)
(define bifrost-check-thaw
  -> (= (let X 41 (thaw (freeze (+ X 1)))) 42))

(insert-after bifrost-check-eval eval)
(define bifrost-check-eval
  -> (= (eval [+ 20 22]) 42))

(insert-after (call if) bifrost-check-eval)
(if (and (bifrost-check-thaw) (bifrost-check-eval))
    (output "BIFROST-PASS shen-ocaml ~A~%" (version))
    (simple-error "shen-ocaml kernel contract failed"))
