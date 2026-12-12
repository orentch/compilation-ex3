package ast;

import types.*;
import symboltable.*;

public class AstStmtWhile extends AstStmt
{
	public AstExp cond;
	public AstStmtList body;

	/*******************/
	/*  CONSTRUCTOR(S) */
	/*******************/
	public AstStmtWhile(AstExp cond, AstStmtList body)
	{
		this.cond = cond;
		this.body = body;
	}

	@Override
	public Type semantMe()
	{
		if (cond == null || cond.semantMe() != TypeInt.getInstance())
		{
			throwError();
		}

		SymbolTable.getInstance().beginScope();
		if (body != null)
		{
			body.semantMe();
		}
		SymbolTable.getInstance().endScope();

		return null;
	}
}